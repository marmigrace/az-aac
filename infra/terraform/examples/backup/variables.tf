variable "subscription_id" {
  description = "Subscription containing the VM and vault."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id)) && startswith(lower(var.source_vm_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Choose the same subscription as the source VM."
  }
}
variable "source_vm_id" {
  description = "Full resource ID of the approved standalone VM. Never pass a scale set or an instance path."
  type        = string
  nullable    = false
}

variable "vault_name" {
  description = "Existing Recovery Services vault with verified deletion safeguards."
  type        = string
  nullable    = false
}

variable "vault_resource_group_name" {
  description = "Resource group containing the existing vault. The source VM can have a different group."
  type        = string
  nullable    = false
}

variable "policy_name" {
  description = "New dedicated policy. This profile limits the name to 3 to 50 letters and digits, starting with a letter."
  type        = string
  nullable    = false
}

variable "backup_time_utc" {
  description = "Daily backup start in UTC on the hour or half hour, as HH:MM."
  type        = string
  nullable    = false
}

variable "retention_days" {
  description = "Approved daily retention. This profile accepts whole days from 7 to 365."
  type        = number
  nullable    = false
}
