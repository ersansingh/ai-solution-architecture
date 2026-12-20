# Implements: T-008 (state backend). Applied ONCE by a human with approval, from a workstation:
#   terraform init && terraform apply -var subscription_id=<id>
# It creates only the locked Storage account that holds remote state for envs/*. Its own state is local and
# is not committed (*.tfstate is git-ignored); re-create or import it if lost.
terraform {
  required_version = ">= 1.9.0, < 2.0.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.10" }
  }
}

provider "azurerm" {
  features {}
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

variable "subscription_id" {
  type        = string
  description = "Azure subscription that holds the state account."
}

variable "location" {
  type    = string
  default = "centralindia"
}

variable "name_suffix" {
  type        = string
  description = "Short unique suffix (3-6 lower-case alphanumerics) for the globally unique storage account name."
  validation {
    condition     = can(regex("^[a-z0-9]{3,6}$", var.name_suffix))
    error_message = "name_suffix must be 3-6 lower-case alphanumerics."
  }
}

variable "allowed_ip_ranges" {
  type        = list(string)
  default     = []
  description = "Public IPv4 addresses/CIDRs (not RFC1918) allowed to reach the state account: the approver's egress and the CI runner egress."
}

locals {
  tags = {
    app        = "customer-churn-prediction"
    owner      = "platform"
    data_class = "internal"
    managed_by = "terraform"
    purpose    = "tfstate"
  }
}

resource "azurerm_resource_group" "state" {
  name     = "rg-churn-tfstate"
  location = var.location
  tags     = local.tags
}

resource "azurerm_storage_account" "state" {
  name                            = "stchurntfstate${var.name_suffix}"
  resource_group_name             = azurerm_resource_group.state.name
  location                        = azurerm_resource_group.state.location
  account_tier                    = "Standard"
  account_replication_type        = "ZRS"
  min_tls_version                 = "TLS1_2"
  https_traffic_only_enabled      = true
  shared_access_key_enabled       = false
  allow_nested_items_to_be_public = false
  # Deviation D-1 (devops hand-off): the state account holds no customer data and must be reachable from GitHub-hosted
  # runners, so the network is public but locked down to `allowed_ip_ranges` (default deny) and Entra-only auth.
  public_network_access_enabled = true
  tags                          = local.tags

  network_rules {
    default_action = "Deny"
    ip_rules       = var.allowed_ip_ranges
    bypass         = ["AzureServices"]
  }

  blob_properties {
    versioning_enabled = true
    delete_retention_policy {
      days = 30
    }
  }
}

resource "azurerm_storage_container" "state" {
  for_each              = toset(["dev", "staging", "prod", "dr"])
  name                  = "tfstate-${each.key}"
  storage_account_id    = azurerm_storage_account.state.id
  container_access_type = "private"
}

resource "azurerm_management_lock" "state" {
  name       = "do-not-delete"
  scope      = azurerm_storage_account.state.id
  lock_level = "CanNotDelete"
  notes      = "Holds Terraform state for customer-churn-prediction."
}

output "storage_account_name" {
  value = azurerm_storage_account.state.name
}

output "storage_account_id" {
  value = azurerm_storage_account.state.id
}
