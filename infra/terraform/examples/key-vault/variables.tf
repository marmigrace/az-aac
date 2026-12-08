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

# Optional. Defaults match the module, which also validates the values.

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

variable "diagnostic_settings" {
  description = "Send logs and metrics to Log Analytics. Empty creates none."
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
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = null
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}
