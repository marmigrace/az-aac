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
  description = "PostgreSQL major version, 15 or later."
  type        = string
  nullable    = false
  validation {
    condition     = try(tonumber(regex("^[0-9]+$", var.server_version)) >= 15, false)
    error_message = "Use PostgreSQL 15 or later; 14 leaves Azure standard support on 31 January 2027."
  }
}

variable "storage_mb" {
  type     = number
  nullable = false
}

variable "storage_autogrow_enabled" {
  description = "Azure grows storage when it runs low. Raise storage_mb to match before the next apply: a smaller value replaces the server."
  type        = bool
  default     = false
  nullable    = false
}

variable "ssl_min_protocol_version" {
  description = "Lowest TLS version the server accepts. TLSv1.2 is the Azure default."
  type        = string
  default     = "TLSv1.2"
  nullable    = false
  validation {
    condition     = contains(["TLSv1.2", "TLSv1.3"], var.ssl_min_protocol_version)
    error_message = "Use TLSv1.2 or TLSv1.3."
  }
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
  validation {
    condition     = contains(["Group", "ServicePrincipal", "User"], var.entra_administrator.principal_type)
    error_message = "principal_type must be Group, ServicePrincipal or User."
  }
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
  description = "Custom window in UTC. Null keeps Azure's system-managed schedule."
  type = object({
    day_of_week  = string
    start_hour   = number
    start_minute = number
  })
  default = null
  validation {
    condition     = var.maintenance_window == null ? true : contains(["0", "1", "2", "3", "4", "5", "6"], var.maintenance_window.day_of_week)
    error_message = "day_of_week must be 0 (Sunday) to 6."
  }
  validation {
    condition     = var.maintenance_window == null ? true : contains(range(24), var.maintenance_window.start_hour)
    error_message = "start_hour must be a whole number from 0 to 23."
  }
  validation {
    condition     = var.maintenance_window == null ? true : contains(range(60), var.maintenance_window.start_minute)
    error_message = "start_minute must be a whole number from 0 to 59."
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
  validation {
    condition     = alltrue([for s in values(var.diagnostic_settings) : length(s.log_categories) == 0 || length(s.log_groups) == 0])
    error_message = "Use log_categories or log_groups, not both. To use log_categories, set log_groups = []."
  }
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
