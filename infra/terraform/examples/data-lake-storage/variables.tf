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

variable "private_endpoint_subnet_id" {
  type        = string
  nullable    = false
  description = "Give the existing endpoint subnet ID in this subscription."
}

variable "blob_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing privatelink.blob.core.windows.net DNS zone ID."
}

variable "dfs_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing privatelink.dfs.core.windows.net DNS zone ID."
}

variable "log_analytics_workspace_id" {
  type        = string
  nullable    = false
  description = "Supply a Log Analytics workspace resource ID for storage logs."
}

variable "recovery_decision_ref" {
  type        = string
  nullable    = false
  description = "Give a BLOB-STD-010 decision reference of 4 to 64 letters, digits, dots, dashes or underscores."
}

variable "recovery_test_ref" {
  type        = string
  nullable    = false
  description = "Give a recovery test reference of 4 to 64 letters, digits, dots, dashes or underscores."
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
    condition     = startswith(lower(var.private_endpoint_subnet_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use private_endpoint_subnet_id in the deployment subscription."
  }
}
