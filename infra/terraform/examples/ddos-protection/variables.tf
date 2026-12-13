variable "subscription_id" {
  description = "Target subscription ID for the example root."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id)) && startswith(lower(var.action_group_id), "/subscriptions/${lower(var.subscription_id)}/")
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

variable "action_group_id" {
  description = "Action group with a tested receiver."
  type        = string
  nullable    = false
}

variable "public_ip_ids" {
  description = "Map of stable short labels to existing public IP IDs in the plan subscription."
  type        = map(string)
  nullable    = false
}
