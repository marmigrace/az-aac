variable "subscription_id" {
  type     = string
  nullable = false
}

variable "name" {
  type     = string
  nullable = false
}

variable "resource_group_name" {
  type     = string
  nullable = false
}

variable "location" {
  type     = string
  nullable = false
}

variable "tenant_id" {
  type     = string
  nullable = false
}

variable "tags" {
  type     = map(string)
  nullable = false
}

variable "private_endpoint_subnet_id" {
  type     = string
  nullable = false
}

variable "private_dns_zone_id" {
  type     = string
  nullable = false
}

# Optional. Defaults match the module except for the baseline delete lock.

variable "sku_name" {
  description = "standard or premium. Premium adds HSM-protected keys."
  type        = string
  default     = "standard"
  nullable    = false
}

variable "soft_delete_retention_days" {
  description = "Days that deleted vaults and objects can be recovered. Cannot be changed after the vault is created."
  type        = number
  default     = 90
  nullable    = false
}

variable "purge_protection" {
  description = "Stops anyone purging the deleted vault or its objects before retention ends. WARNING: once enabled it cannot be disabled. Set false only for a throwaway test vault."
  type        = bool
  default     = true
  nullable    = false
}

variable "trusted_service_access_enabled" {
  description = "Let trusted Microsoft services bypass the vault firewall, even with public access disabled. Enable only with an approved exception."
  type        = bool
  default     = false
  nullable    = false
}

variable "log_analytics_workspace_id" {
  description = "Resource ID of the Log Analytics workspace that receives the AuditEvent log, in resource-specific tables (AZKVAuditLogs). Null creates no diagnostic setting. Do not also set diagnostic_settings, so one vault does not get two settings."
  type        = string
  default     = null
  validation {
    condition     = var.log_analytics_workspace_id == null || length(var.diagnostic_settings) == 0
    error_message = "Set log_analytics_workspace_id or diagnostic_settings, not both, so one vault does not get two diagnostic settings."
  }
}

variable "diagnostic_settings" {
  description = "The vault module's own input. It cannot set resource-specific tables, so prefer log_analytics_workspace_id. Empty creates none."
  type = map(object({
    name                        = optional(string)
    log_categories              = optional(set(string), [])
    log_groups                  = optional(set(string), ["allLogs"])
    metric_categories           = optional(set(string), ["AllMetrics"])
    workspace_resource_id       = optional(string)
    storage_account_resource_id = optional(string)
  }))
  default  = {}
  nullable = false
}

variable "lock" {
  description = "The example requests CanNotDelete. Explicit null removes the lock only for separately authorised removal."
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = { kind = "CanNotDelete" }
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}
