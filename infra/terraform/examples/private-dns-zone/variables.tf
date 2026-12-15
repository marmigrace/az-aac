variable "subscription_id" {
  description = "Subscription containing the existing resource group for the new zone."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "Supply the subscription ID as a GUID."
  }
}

variable "name" {
  description = "Approved Private Link DNS zone name."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Name of the existing resource group for the zone."
  type        = string
  nullable    = false
}

variable "virtual_network_links" {
  description = "Stable link names mapped to full virtual network resource IDs. No links by default."
  type        = map(string)
  default     = {}
  nullable    = false
}

variable "tags" {
  description = "Required cost_centre, owner, environment and data_classification tags, plus any additional tags."
  type        = map(string)
  nullable    = false
}
