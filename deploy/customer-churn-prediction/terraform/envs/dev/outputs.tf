output "resource_group_name" {
  value = azurerm_resource_group.this.name
}

output "data_lake_name" {
  value = module.data_lake.storage_account_name
}

output "log_workspace_id" {
  value = module.observability.workspace_id
}

output "pipeline_client_ids" {
  value = module.identity.pipeline_client_ids
}
