variable "gateway_subnet_id" {
  type        = string
  description = "Existing dedicated GatewaySubnet in the hub virtual network."
  nullable    = false
}

variable "location" {
  type        = string
  description = "Approved Azure region for this service."
  nullable    = false
}

variable "name" {
  type        = string
  description = "Resource name. Use the documented service naming convention."
  nullable    = false
}

variable "public_ip_ids" {
  type        = list(string)
  description = "Two distinct static Standard public IPv4 resource IDs in stable instance order."
  nullable    = false
}

variable "resource_group_name" {
  type        = string
  description = "Existing resource group in the target subscription."
  nullable    = false
}

variable "subscription_id" {
  type        = string
  description = "Target subscription ID supplied outside source control."
  nullable    = false

  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id))
    error_message = "Provide a subscription ID in GUID format."
  }
}

variable "tags" {
  type        = map(string)
  description = "Cost allocation, owner, environment and classification. Additional tags must be unique regardless of case."
  nullable    = false
}
