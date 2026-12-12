variable "subscription_id" {
  description = "Subscription containing the existing resource group."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "Supply the subscription ID as a GUID."
  }
}

variable "name" {
  description = "Name of the new firewall."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Azure region selected by the owner."
  type        = string
  nullable    = false
}

variable "subnet_id" {
  description = "ID of the existing dedicated AzureFirewallSubnet."
  type        = string
  nullable    = false
}

variable "public_ip_address_id" {
  description = "ID of an available Standard static public IP address."
  type        = string
  nullable    = false
}

variable "firewall_policy_id" {
  description = "ID of the reviewed Standard Firewall Policy."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Cost allocation and ownership tags for this resource."
  type        = map(string)
  nullable    = false
}
