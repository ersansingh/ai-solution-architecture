# Implements: T-008, NFR-07 (CMK, private endpoint only), TC-32. Key Vault (premium) with RBAC, purge protection
# and one customer-managed key for the data lake. The key is a data-plane object: the identity running Terraform
# needs "Key Vault Crypto Officer" and a network path to the vault. With public access off that path must be a
# runner inside the VNet, or an approver sets `public_network_access_for_bootstrap` for the first apply only.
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
variable "tenant_id" { type = string }
variable "private_endpoint_subnet_id" { type = string }
variable "private_dns_zone_id" { type = string }

variable "public_network_access_for_bootstrap" {
  type        = bool
  default     = false
  description = "Temporary, approver-only switch for the first apply (see header). Must be false in committed tfvars."
}

resource "azurerm_key_vault" "this" {
  name                          = "kv-${var.name_prefix}-${var.name_suffix}"
  location                      = var.location
  resource_group_name           = var.resource_group_name
  tenant_id                     = var.tenant_id
  sku_name                      = "premium"
  rbac_authorization_enabled    = true
  purge_protection_enabled      = true
  soft_delete_retention_days    = 90
  public_network_access_enabled = var.public_network_access_for_bootstrap
  tags                          = var.tags

  network_acls {
    default_action = "Deny"
    bypass         = "AzureServices" # needed so Storage can use the CMK
  }
}

resource "azurerm_private_endpoint" "vault" {
  name                = "pe-${azurerm_key_vault.this.name}"
  location            = var.location
  resource_group_name = var.resource_group_name
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "vault"
    private_connection_resource_id = azurerm_key_vault.this.id
    subresource_names              = ["vault"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}

resource "azurerm_key_vault_key" "data_lake" {
  name         = "cmk-data-lake"
  key_vault_id = azurerm_key_vault.this.id
  key_type     = "RSA-HSM"
  key_size     = 3072
  key_opts     = ["wrapKey", "unwrapKey"]

  rotation_policy {
    automatic {
      time_before_expiry = "P30D"
    }
    expire_after         = "P1Y"
    notify_before_expiry = "P45D"
  }
}

output "key_vault_id" {
  value = azurerm_key_vault.this.id
}

output "data_lake_key_id" {
  description = "Versionless key ID so rotation does not need a re-apply."
  value       = azurerm_key_vault_key.data_lake.versionless_id
}
