variable "name" {
  description = "New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,38}[a-z0-9]$", var.name))
    error_message = "Use 3 to 40 lower-case letters, digits or internal hyphens. Start with a letter."
  }
}

variable "resource_group_name" {
  description = "Existing group for the new resources."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9_().-]{1,90}$", var.resource_group_name)) && !endswith(var.resource_group_name, ".")
    error_message = "Use a resource group name of 1 to 90 characters without a trailing full stop."
  }
}

variable "location" {
  description = "Approved Azure region in short form. Check service and zone support before use."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,39}$", var.location))
    error_message = "Use a lower-case Azure region code without spaces."
  }
}

variable "tags" {
  description = "Tags including owner, environment, cost_centre and data_classification."
  type        = map(string)
  nullable    = false
  validation {
    condition     = length(var.tags) <= 50 && length(distinct([for k in keys(var.tags) : lower(k)])) == length(var.tags) && alltrue([for k in ["cost_centre", "owner", "environment", "data_classification"] : try(trimspace(var.tags[k]) != "", false)]) && alltrue([for k, v in var.tags : try(trimspace(k) == k && length(k) > 0 && length(k) <= 512 && length(v) <= 256 && !can(regex("[<>%&?/:]", k)), false)])
    error_message = "Supply the four nonblank required tags. Use distinct keys regardless of case and respect Azure tag limits."
  }
}

variable "network_watcher_name" {
  description = "Existing regional watcher name in resource_group_name."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,78}[a-zA-Z0-9_]$", var.network_watcher_name))
    error_message = "Supply a watcher name, not a path."
  }
}

variable "virtual_network_id" {
  description = "Virtual network to monitor."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[a-z0-9_().-]{1,90}/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+$", var.virtual_network_id))
    error_message = "Use the full resource ID of the approved virtual network to monitor."
  }
}

variable "storage_account_id" {
  description = "Dedicated Standard StorageV2 destination."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[a-z0-9_().-]{1,90}/providers/Microsoft[.]Storage/storageAccounts/[a-z0-9]{3,24}$", var.storage_account_id))
    error_message = "Use the full resource ID of the approved dedicated standard storagev2 destination."
  }
}

variable "dedicated_storage_confirmed" {
  description = "Confirm a dedicated empty account with no existing lifecycle rules at onboarding."
  type        = bool
  nullable    = false
}

variable "retention_days" {
  description = "Approved retention in whole days from 1 to 365 under this profile."
  type        = number
  nullable    = false
  validation {
    condition     = var.retention_days >= 1 && var.retention_days <= 365 && floor(var.retention_days) == var.retention_days
    error_message = "Choose 1 to 365 whole days."
  }
}
