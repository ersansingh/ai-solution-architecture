# Implements: T-008, FR-DATA-01, NFR-07, NFR-08 (design p4 medallion). ADLS Gen2 with bronze/silver/gold zones:
# ZRS, TLS 1.2, no shared keys, no public network, CMK from Key Vault, private endpoints for blob and dfs.
terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.10" }
  }
}

variable "name_prefix" { type = string }
variable "name_suffix" { type = string }
variable "location" { type = string }
variable "resource_group_name" { type = string }
variable "tags" { type = map(string) }
variable "key_vault_id" { type = string }
variable "cmk_key_id" { type = string }
variable "private_endpoint_subnet_id" { type = string }
variable "private_dns_zone_ids" {
  type        = map(string)
  description = "Map with keys blob and dfs."
}

variable "containers" {
  type    = list(string)
  default = ["bronze", "silver", "gold", "mlflow", "feast"]
}

resource "azurerm_user_assigned_identity" "storage" {
  name                = "id-${var.name_prefix}-datalake"
  location            = var.location
  resource_group_name = var.resource_group_name
  tags                = var.tags
}

resource "azurerm_role_assignment" "cmk_user" {
  scope                = var.key_vault_id
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_user_assigned_identity.storage.principal_id
}

resource "azurerm_storage_account" "lake" {
  name                            = "st${replace(var.name_prefix, "-", "")}${var.name_suffix}"
  location                        = var.location
  resource_group_name             = var.resource_group_name
  account_tier                    = "Standard"
  account_kind                    = "StorageV2"
  account_replication_type        = "ZRS"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  https_traffic_only_enabled      = true
  shared_access_key_enabled       = false
  allow_nested_items_to_be_public = false
  public_network_access_enabled   = false
  local_user_enabled              = false
  tags                            = var.tags

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.storage.id]
  }

  customer_managed_key {
    key_vault_key_id          = var.cmk_key_id
    user_assigned_identity_id = azurerm_user_assigned_identity.storage.id
  }

  blob_properties {
    delete_retention_policy {
      days = 30
    }
  }

  depends_on = [azurerm_role_assignment.cmk_user]
}

resource "azurerm_storage_container" "zone" {
  for_each              = toset(var.containers)
  name                  = each.key
  storage_account_id    = azurerm_storage_account.lake.id
  container_access_type = "private"
}

resource "azurerm_private_endpoint" "lake" {
  for_each            = toset(["blob", "dfs"])
  name                = "pe-${azurerm_storage_account.lake.name}-${each.key}"
  location            = var.location
  resource_group_name = var.resource_group_name
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = each.key
    private_connection_resource_id = azurerm_storage_account.lake.id
    subresource_names              = [each.key]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [var.private_dns_zone_ids[each.key]]
  }
}

output "storage_account_id" {
  value = azurerm_storage_account.lake.id
}

output "storage_account_name" {
  value = azurerm_storage_account.lake.name
}
