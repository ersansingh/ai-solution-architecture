# Implements: T-008, T-009. Dev foundation: network, logging, Key Vault + CMK, ADLS Gen2, identities.
# Environment names follow OD-10; zone-redundant storage follows OD-13 (3 zones). Region is a variable (plan section 1).
locals {
  environment = "dev"
  name_prefix = "churn-${local.environment}"
  tags = {
    app         = "customer-churn-prediction"
    environment = local.environment
    owner       = "data-platform"
    data_class  = "masked-sample"
    cost_center = "churn-prediction"
    managed_by  = "terraform"
  }
}

resource "azurerm_resource_group" "this" {
  name     = "rg-${local.name_prefix}"
  location = var.location
  tags     = local.tags
}

module "network" {
  source              = "../../modules/network"
  name_prefix         = local.name_prefix
  location            = var.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.tags
}

module "observability" {
  source              = "../../modules/observability"
  name_prefix         = local.name_prefix
  location            = var.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.tags
  retention_days      = 30
}

module "key_vault" {
  source                              = "../../modules/key-vault"
  name_prefix                         = "churn-${local.environment}"
  name_suffix                         = var.name_suffix
  location                            = var.location
  resource_group_name                 = azurerm_resource_group.this.name
  tags                                = local.tags
  tenant_id                           = var.tenant_id
  private_endpoint_subnet_id          = module.network.subnet_ids["private-endpoints"]
  private_dns_zone_id                 = module.network.private_dns_zone_ids["vault"]
  public_network_access_for_bootstrap = var.key_vault_public_network_access_for_bootstrap
}

module "data_lake" {
  source                     = "../../modules/data-lake"
  name_prefix                = local.name_prefix
  name_suffix                = var.name_suffix
  location                   = var.location
  resource_group_name        = azurerm_resource_group.this.name
  tags                       = local.tags
  key_vault_id               = module.key_vault.key_vault_id
  cmk_key_id                 = module.key_vault.data_lake_key_id
  private_endpoint_subnet_id = module.network.subnet_ids["private-endpoints"]
  private_dns_zone_ids       = module.network.private_dns_zone_ids
}

module "identity" {
  source                   = "../../modules/identity"
  environment              = local.environment
  github_repository        = var.github_repository
  resource_group_id        = azurerm_resource_group.this.id
  state_storage_account_id = var.state_storage_account_id
}
