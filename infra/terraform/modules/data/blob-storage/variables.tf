variable "name" {
  description = "Globally unique storage account name."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z0-9]{3,24}$", var.name))
    error_message = "Storage account name must be 3-24 lowercase letters and numbers."
  }
}

variable "resource_group_name" {
  description = "Name of an existing resource group."
  type        = string
  nullable    = false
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
  description = "BLOB-STD-008: cost_centre, owner, environment and data_classification, all non-blank."
  type        = map(string)
  nullable    = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "BLOB-STD-008 (GR-003) requires nonblank cost_centre, owner, environment and data_classification tags."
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
  description = "Private DNS zone for the blob service (privatelink.blob.core.windows.net in Azure public cloud)."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("/privateDnsZones/[^/ ]+$", var.private_dns_zone_id))
    error_message = "Provide the resource ID of a private DNS zone."
  }
}

variable "log_analytics_workspace_id" {
  description = "BLOB-STD-007: the Log Analytics workspace that receives the blob service logs. You supply it."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)/providers/Microsoft\\.OperationalInsights/workspaces/[^/ ]+$", var.log_analytics_workspace_id))
    error_message = "Provide the resource ID of a Log Analytics workspace (Microsoft.OperationalInsights/workspaces)."
  }
}

variable "diagnostic_setting_name" {
  type     = string
  default  = "diag-blob"
  nullable = false
  validation {
    condition     = length(trimspace(var.diagnostic_setting_name)) > 0 && length(var.diagnostic_setting_name) <= 260
    error_message = "Name must be 1 to 260 characters and not blank."
  }
}

variable "account_replication_type" {
  description = "BLOB-STD-004: ZRS or GZRS."
  type        = string
  default     = "ZRS"
  nullable    = false
  validation {
    condition     = contains(["ZRS", "GZRS"], var.account_replication_type)
    error_message = "BLOB-STD-004: use ZRS or GZRS. LRS needs an approved exception and a change to this module."
  }
}

variable "soft_delete_retention_days" {
  description = "BLOB-STD-005: days that deleted blobs and containers can be recovered, from 7 to 365."
  type        = number
  default     = 7
  nullable    = false
  validation {
    condition     = var.soft_delete_retention_days == floor(var.soft_delete_retention_days) && var.soft_delete_retention_days >= 7 && var.soft_delete_retention_days <= 365
    error_message = "BLOB-STD-005: use a whole number from 7 to 365."
  }
}

variable "version_retention_days" {
  description = "BLOB-STD-010: days after creation before a lifecycle rule deletes a blob version."
  type        = number
  default     = 90
  nullable    = false
  validation {
    condition     = var.version_retention_days == floor(var.version_retention_days) && var.version_retention_days >= 1 && var.version_retention_days <= 99999
    error_message = "BLOB-STD-010: use a whole number from 1 to 99999."
  }
}

variable "trusted_service_access_enabled" {
  description = "Let trusted Microsoft services bypass the storage firewall. Enable only with an approved GR-001 exception."
  type        = bool
  default     = false
  nullable    = false
}

variable "defender_for_storage_enabled" {
  description = "BLOB-STD-011: Defender for Storage on the account. Set false only in a non-production environment where the security owner accepts the risk."
  type        = bool
  default     = true
  nullable    = false
}

variable "lock" {
  description = "BLOB-STD-006: a CanNotDelete lock on the account. Omit it to get the lock. Set it to null only with an approved exception."
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = {
    kind = "CanNotDelete"
  }
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "BLOB-STD-006: only CanNotDelete is supported. Set lock = null only with an approved exception."
  }
}
