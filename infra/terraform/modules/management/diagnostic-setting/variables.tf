variable "enabled" {
  description = "Create the diagnostic setting. False creates nothing."
  type        = bool
  default     = false
  nullable    = false
  validation {
    condition     = !var.enabled || length(var.log_categories) + length(var.category_groups) > 0
    error_message = "AZMON-STD-006: when enabled, give at least one log category or category group. Metric categories alone send no resource logs."
  }
}

variable "name" {
  description = "Name of the one diagnostic setting this module manages."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.name)) > 0 && length(var.name) <= 260
    error_message = "Name must be 1 to 260 characters and not blank."
  }
}

variable "resource_id" {
  description = "Resource ID of the existing resource to monitor."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^/subscriptions/[^/ ]+/resourceGroups/[^/ ]+/providers/[^/ ]+/[^ ]+$", var.resource_id))
    error_message = "Provide a resource ID such as /subscriptions/<id>/resourceGroups/<name>/providers/<namespace>/<type>/<name>."
  }
}

variable "workspace_id" {
  description = "Resource ID of the existing Log Analytics workspace."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[^/ ]+/resourceGroups/[^/ ]+/providers/Microsoft\\.OperationalInsights/workspaces/[^/ ]+$", var.workspace_id))
    error_message = "Provide the resource ID of a Log Analytics workspace (Microsoft.OperationalInsights/workspaces)."
  }
}

variable "log_categories" {
  description = "Log categories to send, for example AuditEvent."
  type        = list(string)
  default     = []
  nullable    = false
}

variable "category_groups" {
  description = "Log category groups to send, for example allLogs."
  type        = list(string)
  default     = []
  nullable    = false
}

variable "metric_categories" {
  description = "Metric categories to send, for example AllMetrics."
  type        = list(string)
  default     = []
  nullable    = false
}

variable "log_analytics_destination_type" {
  description = "Null for the AzureDiagnostics table, or Dedicated for resource-specific tables."
  type        = string
  default     = null
  validation {
    condition     = var.log_analytics_destination_type == null || var.log_analytics_destination_type == "Dedicated"
    error_message = "Use null for the AzureDiagnostics table or \"Dedicated\" for resource-specific tables."
  }
}
