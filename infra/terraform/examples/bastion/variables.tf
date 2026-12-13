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
  description = "Approved Azure region in short form. Check service and zone support before use."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Tags including owner, environment, cost_centre and data_classification."
  type        = map(string)
  nullable    = false
}

variable "virtual_network_name" {
  description = "Existing virtual network containing AzureBastionSubnet."
  type        = string
  nullable    = false
}

variable "network_resource_group_name" {
  description = "Existing network resource group."
  type        = string
  nullable    = false
}

variable "scale_units" {
  description = "Approved concurrent session capacity in whole units from 2 to 50."
  type        = number
  nullable    = false
}
