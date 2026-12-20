# Implements: T-009, FR-SEC-02, ADR-7 (CI holds no cluster credentials), plan section 1 (read-only sources).
# Entra groups, the scoring-API app roles that APIM checks, and GitHub OIDC federation for Terraform.
# Nothing here grants any permission on CRM, billing or marketing campaign execution (TC-39).
terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.10" }
    azuread = { source = "hashicorp/azuread", version = "~> 3.0" }
    random  = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

variable "environment" { type = string }
variable "github_repository" {
  type        = string
  description = "owner/name of the GitHub repository allowed to assume the pipeline identities."
  validation {
    condition     = can(regex("^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", var.github_repository))
    error_message = "github_repository must look like owner/name."
  }
}
variable "resource_group_id" { type = string }
variable "state_storage_account_id" { type = string }

locals {
  # Role value -> group. Values are the claims the CRM/APIM policy checks (FR-SEC-02).
  roles = {
    "Churn.Score.Read"      = { group = "churn-cs-reps", description = "Customer service reps: read a customer's score and drivers." }
    "Churn.Threshold.Admin" = { group = "churn-marketing", description = "Marketing: change risk bands and the campaign threshold." }
    "Churn.Model.Promote"   = { group = "churn-data-science", description = "Data science: approve model promotion and read monitoring." }
    "Churn.Privileged"      = { group = "churn-privileged", description = "Privileged data access (unmasked), break-glass, audited." }
  }
}

resource "random_uuid" "role" {
  for_each = local.roles
}

resource "azuread_group" "this" {
  for_each         = local.roles
  display_name     = "${each.value.group}-${var.environment}"
  security_enabled = true
  description      = each.value.description
}

resource "azuread_application" "api" {
  display_name     = "churn-scoring-api-${var.environment}"
  sign_in_audience = "AzureADMyOrg"

  dynamic "app_role" {
    for_each = local.roles
    content {
      id                   = random_uuid.role[app_role.key].result
      value                = app_role.key
      display_name         = app_role.key
      description          = app_role.value.description
      allowed_member_types = ["User", "Application"]
      enabled              = true
    }
  }
}

resource "azuread_service_principal" "api" {
  client_id                    = azuread_application.api.client_id
  app_role_assignment_required = true
}

resource "azuread_app_role_assignment" "group" {
  for_each            = local.roles
  app_role_id         = random_uuid.role[each.key].result
  principal_object_id = azuread_group.this[each.key].object_id
  resource_object_id  = azuread_service_principal.api.object_id
}

# GitHub OIDC: no client secrets exist. `plan` runs on pull requests with Reader; `apply` only from the
# `dev` GitHub environment (which carries the approval rule) with Contributor on the resource group.
locals {
  pipelines = {
    plan = {
      subject = "repo:${var.github_repository}:pull_request"
      role    = "Reader"
    }
    apply = {
      subject = "repo:${var.github_repository}:environment:${var.environment}"
      role    = "Contributor"
    }
  }
}

resource "azuread_application" "pipeline" {
  for_each         = local.pipelines
  display_name     = "churn-terraform-${each.key}-${var.environment}"
  sign_in_audience = "AzureADMyOrg"
}

resource "azuread_service_principal" "pipeline" {
  for_each  = local.pipelines
  client_id = azuread_application.pipeline[each.key].client_id
}

resource "azuread_application_federated_identity_credential" "github" {
  for_each       = local.pipelines
  application_id = azuread_application.pipeline[each.key].id
  display_name   = "github-${each.key}-${var.environment}"
  description    = "GitHub Actions OIDC for terraform ${each.key}"
  audiences      = ["api://AzureADTokenExchange"]
  issuer         = "https://token.actions.githubusercontent.com"
  subject        = each.value.subject
}

resource "azurerm_role_assignment" "pipeline_scope" {
  for_each             = local.pipelines
  scope                = var.resource_group_id
  role_definition_name = each.value.role
  principal_id         = azuread_service_principal.pipeline[each.key].object_id
}

# Both identities read and lock state in the environment's state container.
resource "azurerm_role_assignment" "pipeline_state" {
  for_each             = local.pipelines
  scope                = var.state_storage_account_id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azuread_service_principal.pipeline[each.key].object_id
}

output "pipeline_client_ids" {
  description = "Set these as GitHub environment variables AZURE_CLIENT_ID_PLAN / AZURE_CLIENT_ID_APPLY (not secrets)."
  value       = { for k, a in azuread_application.pipeline : k => a.client_id }
}

output "group_object_ids" {
  value = { for k, g in azuread_group.this : k => g.object_id }
}
