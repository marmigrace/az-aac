variable "name" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$", var.name))
    error_message = "Server name must be 3-63 lower case letters, numbers or hyphens."
  }
}

variable "resource_group_name" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.resource_group_name)) > 0
    error_message = "Provide an existing resource group name."
  }
}

variable "location" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && var.location == trimspace(var.location)
    error_message = "Provide a region without surrounding whitespace."
  }
}

variable "tags" {
  type     = map(string)
  nullable = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 requires nonblank cost_centre, owner, environment and data_classification tags."
  }
}

variable "sku_name" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("^(GP|MO)_", var.sku_name))
    error_message = "Use a General Purpose or Memory Optimized size; Burstable has no high availability."
  }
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
  description = "Microsoft Entra administrator. A group is recommended."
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
  validation {
    condition     = can(regex("/virtualNetworks/[^/]+/subnets/[^/ ]+$", var.private_endpoint_subnet_id))
    error_message = "Provide the resource ID of a subnet."
  }
}

variable "private_dns_zone_id" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("/privateDnsZones/[^/ ]+$", var.private_dns_zone_id))
    error_message = "Provide the resource ID of a private DNS zone."
  }
}

variable "high_availability_mode" {
  description = "ZoneRedundant, SameZone, or null for none."
  type        = string
  default     = "ZoneRedundant"
  validation {
    condition     = var.high_availability_mode == null ? true : contains(["ZoneRedundant", "SameZone"], var.high_availability_mode)
    error_message = "Use ZoneRedundant, SameZone or null."
  }
}

variable "backup_retention_days" {
  type     = number
  default  = 7
  nullable = false
  validation {
    condition     = var.backup_retention_days >= 7 && var.backup_retention_days <= 35
    error_message = "Retention must be 7 to 35 days."
  }
}

variable "geo_redundant_backup_enabled" {
  description = "Set at creation only. Decide from your recovery requirement."
  type        = bool
  default     = false
  nullable    = false
}

variable "maintenance_window" {
  type = object({
    day_of_week  = string
    start_hour   = number
    start_minute = number
  })
  default = {
    day_of_week  = "0"
    start_hour   = 0
    start_minute = 0
  }
  nullable = false
}

variable "diagnostic_settings" {
  type = map(object({
    name                  = optional(string)
    log_groups            = optional(set(string), ["allLogs"])
    metric_categories     = optional(set(string), ["AllMetrics"])
    workspace_resource_id = optional(string)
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
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "Only CanNotDelete is supported."
  }
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}
