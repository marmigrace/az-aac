variable "subscription_id" {
  description = "Target subscription ID for the example root."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id)) && startswith(lower(var.virtual_network_id), "/subscriptions/${lower(var.subscription_id)}/") && startswith(lower(var.storage_account_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Supply a subscription GUID matching all referenced resources."
  }
}

variable "name" {
  description = "New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Existing group for the new resources."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Approved Azure region in short form. Check service and zone support before use."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Tags including owner, environment, cost_centre and data_classification."
  type        = map(string)
  nullable    = false
}

variable "network_watcher_name" {
  description = "Existing regional watcher name in resource_group_name."
  type        = string
  nullable    = false
}

variable "virtual_network_id" {
  description = "Virtual network to monitor."
  type        = string
  nullable    = false
}

variable "storage_account_id" {
  description = "Dedicated Standard StorageV2 destination."
  type        = string
  nullable    = false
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
}
