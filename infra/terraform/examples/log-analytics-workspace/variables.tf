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

variable "retention_in_days" {
  description = "Workspace default retention, from 30 to 730 days. The module validates it."
  type        = number
  nullable    = false
}

variable "tags" {
  type     = map(string)
  nullable = false
}

# Optional. Defaults match the module, which also validates the values.

variable "public_network_access_for_query_enabled" {
  type     = bool
  default  = false
  nullable = false
}

variable "public_network_access_for_ingestion_enabled" {
  type     = bool
  default  = false
  nullable = false
}

variable "local_authentication_enabled" {
  type     = bool
  default  = false
  nullable = false
}

variable "resource_only_permissions_allowed" {
  type     = bool
  default  = false
  nullable = false
}

variable "daily_quota_gb" {
  type    = number
  default = null
}

variable "tables" {
  type = map(object({
    name                    = string
    plan                    = optional(string)
    retention_in_days       = optional(number)
    total_retention_in_days = optional(number)
  }))
  default  = {}
  nullable = false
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
  default = {}
}

variable "application_insights" {
  type = object({
    name             = string
    application_type = optional(string, "web")
  })
  default = null
}
