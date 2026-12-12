variable "subscription_id" {
  description = "Subscription of the existing subnet and new endpoint."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "Supply the subscription ID as a GUID."
  }
}

variable "name" {
  description = "Name of the new private endpoint and its service connection."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Existing resource group for the endpoint."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Region of the existing virtual network."
  type        = string
  nullable    = false
}

variable "subnet_id" {
  description = "Full ID of the existing endpoint subnet."
  type        = string
  nullable    = false
  validation {
    condition     = startswith(lower(var.subnet_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "The endpoint and its virtual network must use the same subscription."
  }
}

variable "target" {
  description = "Supported service and the full resource ID of the existing Premium registry."
  type = object({
    service     = string
    resource_id = string
  })
  nullable = false
}

variable "private_dns_zone_id" {
  description = "ID of the approved existing Private Link zone for Azure Container Registry in Azure public cloud."
  type        = string
  nullable    = false
}

variable "ownership_confirmed" {
  description = "The network and DNS owners checked existing endpoint and record ownership. This is not approval of the connection."
  type        = bool
  nullable    = false
}

variable "tags" {
  description = "Endpoint tags including the four required GR-003 keys."
  type        = map(string)
  nullable    = false
}
