variable "name" {
  type        = string
  nullable    = false
  description = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,23}$", var.name))
    error_message = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
  }
}

variable "resource_group_name" {
  type        = string
  nullable    = false
  description = "Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens."
  validation {
    condition     = can(regex("^[A-Za-z0-9_-]{1,90}$", var.resource_group_name))
    error_message = "Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens."
  }
}

variable "location" {
  type        = string
  nullable    = false
  description = "Supply an approved Azure region code in lower case."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,39}$", var.location))
    error_message = "Supply an approved Azure region code in lower case."
  }
}

variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
  validation {
    condition     = alltrue([for key in ["cost_centre", "environment", "owner", "data_classification"] : try(trimspace(var.tags[key]) != "", false)]) && length(distinct([for key in keys(var.tags) : lower(key)])) == length(var.tags) && alltrue([for k, v in var.tags : try(trimspace(k) == k && k != "" && trimspace(v) != "", false)])
    error_message = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
  }
}

variable "private_endpoint_subnet_id" {
  type        = string
  nullable    = false
  description = "Give the existing endpoint subnet ID in this subscription."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.private_endpoint_subnet_id))
    error_message = "Give the existing endpoint subnet ID in this subscription."
  }
}

variable "blob_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing privatelink.blob.core.windows.net DNS zone ID."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/privateDnsZones/privatelink[.]blob[.]core[.]windows[.]net$", var.blob_zone_id))
    error_message = "Supply the existing privatelink.blob.core.windows.net DNS zone ID."
  }
}

variable "dfs_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing privatelink.dfs.core.windows.net DNS zone ID."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/privateDnsZones/privatelink[.]dfs[.]core[.]windows[.]net$", var.dfs_zone_id))
    error_message = "Supply the existing privatelink.dfs.core.windows.net DNS zone ID."
  }
}

variable "log_analytics_workspace_id" {
  type        = string
  nullable    = false
  description = "Supply a Log Analytics workspace resource ID for storage logs."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]OperationalInsights/workspaces/[a-z0-9_.-]+$", var.log_analytics_workspace_id))
    error_message = "Supply a Log Analytics workspace resource ID for storage logs."
  }
}

variable "recovery_decision_ref" {
  type        = string
  nullable    = false
  description = "Give a BLOB-STD-010 decision reference of 4 to 64 letters, digits, dots, dashes or underscores."
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9._-]{3,63}$", var.recovery_decision_ref))
    error_message = "Give a BLOB-STD-010 decision reference of 4 to 64 letters, digits, dots, dashes or underscores."
  }
}

variable "recovery_test_ref" {
  type        = string
  nullable    = false
  description = "Give a recovery test reference of 4 to 64 letters, digits, dots, dashes or underscores."
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9._-]{3,63}$", var.recovery_test_ref))
    error_message = "Give a recovery test reference of 4 to 64 letters, digits, dots, dashes or underscores."
  }
}
