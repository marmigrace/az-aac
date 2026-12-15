variable "source_vm_id" {
  description = "Full resource ID of the approved standalone VM. Never pass a scale set or an instance path."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[a-z0-9_.()-]{1,90}/providers/Microsoft[.]Compute/virtualMachines/[a-z0-9_-]{1,64}$", var.source_vm_id))
    error_message = "Supply the full Azure resource ID of a virtual machine."
  }
}

variable "vault_name" {
  description = "Existing Recovery Services vault with verified deletion safeguards."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9-]{1,48}[a-zA-Z0-9]$", var.vault_name))
    error_message = "Use a 3 to 50 character vault name starting with a letter and ending with a letter or digit."
  }
}

variable "vault_resource_group_name" {
  description = "Resource group containing the existing vault. The source VM can have a different group."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[A-Za-z0-9_().-]{1,90}$", var.vault_resource_group_name)) && !endswith(var.vault_resource_group_name, ".")
    error_message = "Use a non-empty resource group name of at most 90 characters without a trailing full stop."
  }
}

variable "policy_name" {
  description = "New dedicated policy. This profile limits the name to 3 to 50 letters and digits, starting with a letter."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[A-Za-z][A-Za-z0-9]{2,49}$", var.policy_name))
    error_message = "Use 3 to 50 letters and digits starting with a letter."
  }
}

variable "backup_time_utc" {
  description = "Daily backup start in UTC on the hour or half hour, as HH:MM."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^([01][0-9]|2[0-3]):(00|30)$", var.backup_time_utc))
    error_message = "Use a time from 00:00 to 23:30 UTC in half-hour steps."
  }
}

variable "retention_days" {
  description = "Approved daily retention. This profile accepts whole days from 7 to 365."
  type        = number
  nullable    = false
  validation {
    condition     = var.retention_days >= 7 && var.retention_days <= 365 && floor(var.retention_days) == var.retention_days
    error_message = "Choose 7 to 365 whole days of retention."
  }
}
