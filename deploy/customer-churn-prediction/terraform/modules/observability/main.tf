# Implements: T-008, NFR-08 (audit retention), NFR-11 (design p8). Log Analytics workspace.
# Ingestion and query still use public endpoints; Azure Monitor Private Link Scope is gap D-4 (devops hand-off).
terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.10" }
  }
}

variable "name_prefix" { type = string }
variable "location" { type = string }
variable "resource_group_name" { type = string }
variable "tags" { type = map(string) }

variable "retention_days" {
  type        = number
  default     = 30
  description = "Interactive retention. prod must be >= 365 for the 1-year audit trail (NFR-08)."
  validation {
    condition     = var.retention_days >= 30 && var.retention_days <= 730
    error_message = "retention_days must be between 30 and 730."
  }
}

resource "azurerm_log_analytics_workspace" "this" {
  name                = "log-${var.name_prefix}"
  location            = var.location
  resource_group_name = var.resource_group_name
  sku                 = "PerGB2018"
  retention_in_days   = var.retention_days
  tags                = var.tags
}

output "workspace_id" {
  value = azurerm_log_analytics_workspace.this.id
}
