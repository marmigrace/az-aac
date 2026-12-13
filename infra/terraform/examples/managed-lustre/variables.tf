variable "name" {
  type        = string
  nullable    = false
  description = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
}

variable "resource_group_name" {
  type        = string
  nullable    = false
  description = "Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens."
}

variable "location" {
  type        = string
  nullable    = false
  description = "Supply an approved Azure region code in lower case."
}

variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
}

variable "subnet_id" {
  type        = string
  nullable    = false
  description = "Use the dedicated file system subnet ID in this subscription."
}

variable "zone" {
  type        = string
  nullable    = false
  description = "Choose a supported availability zone numbered 1, 2 or 3."
}

variable "maintenance_start_utc" {
  type        = string
  nullable    = false
  description = "Use a Sunday maintenance start time in UTC, formatted HH:MM."
}

variable "subscription_id" {
  type        = string
  nullable    = false
  description = "Use the approved deployment subscription ID."
  validation {
    condition     = can(regex("(?i)^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$", var.subscription_id))
    error_message = "Supply a subscription GUID."
  }
  validation {
    condition     = startswith(lower(var.subnet_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use subnet_id in the deployment subscription."
  }
}
