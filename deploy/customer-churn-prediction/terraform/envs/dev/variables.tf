variable "subscription_id" {
  type        = string
  description = "Azure subscription for this environment."
}

variable "tenant_id" {
  type        = string
  description = "Entra tenant ID."
}

variable "github_repository" {
  type        = string
  description = "owner/name of the repository whose workflows may assume the pipeline identities."
}

variable "state_storage_account_id" {
  type        = string
  description = "Resource ID of the state account created by ../../bootstrap."
}

variable "name_suffix" {
  type        = string
  description = "3-6 lower-case alphanumerics making Key Vault and Storage names globally unique."
  validation {
    condition     = can(regex("^[a-z0-9]{3,6}$", var.name_suffix))
    error_message = "name_suffix must be 3-6 lower-case alphanumerics."
  }
}

variable "location" {
  type    = string
  default = "centralindia"
}

variable "key_vault_public_network_access_for_bootstrap" {
  type        = bool
  default     = false
  description = "Approver-only, first apply only (see modules/key-vault). Keep false in committed tfvars."
}
