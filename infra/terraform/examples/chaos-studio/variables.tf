variable "subscription_id" {
  description = "Target subscription ID for the example root."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id))
    error_message = "Supply a subscription GUID."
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
  description = "Approved Workspace region. Check residency for discovery data and reports."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Use environment=test with owner, cost_centre and data_classification."
  type        = map(string)
  nullable    = false
}

variable "isolated_group_confirmed" {
  description = "Confirm the entire deployment group is a dedicated test scope with no shared or production resources."
  type        = bool
  nullable    = false
}
