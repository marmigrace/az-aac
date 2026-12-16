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

variable "tags" {
  type     = map(string)
  nullable = false
}

variable "sku_name" {
  type     = string
  nullable = false
}

variable "server_version" {
  type     = string
  nullable = false
}

variable "storage_mb" {
  type     = number
  nullable = false
}

variable "entra_administrator" {
  type = object({
    tenant_id      = string
    object_id      = string
    principal_name = string
    principal_type = optional(string, "Group")
  })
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

variable "storage_autogrow_enabled" {
  description = "Raise storage_mb to match any growth before the next apply: a smaller value replaces the server."
  type        = bool
  default     = false
  nullable    = false
}

variable "ssl_min_protocol_version" {
  type     = string
  default  = "TLSv1.2"
  nullable = false
}

variable "high_availability_mode" {
  description = "ZoneRedundant, SameZone, or null for none."
  type        = string
  default     = "ZoneRedundant"
}

variable "backup_retention_days" {
  type     = number
  default  = 7
  nullable = false
}

variable "geo_redundant_backup_enabled" {
  description = "Set at creation only."
  type        = bool
  default     = false
  nullable    = false
}

variable "maintenance_window" {
  description = "Custom window in UTC. Null keeps Azure's system-managed schedule."
  type = object({
    day_of_week  = string
    start_hour   = number
    start_minute = number
  })
  default = null
}

variable "log_analytics_workspace_id" {
  description = "Resource ID of the Log Analytics workspace that receives PostgreSQLLogs, in a resource-specific table (PGSQLServerLogs). Null creates no diagnostic setting. Do not also set diagnostic_settings, so one server does not get two settings."
  type        = string
  default     = null
  validation {
    condition     = var.log_analytics_workspace_id == null || length(var.diagnostic_settings) == 0
    error_message = "Set log_analytics_workspace_id or diagnostic_settings, not both, so one server does not get two diagnostic settings."
  }
}

variable "diagnostic_settings" {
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
  type     = bool
  default  = false
  nullable = false
}
