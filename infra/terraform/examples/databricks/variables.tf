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

variable "virtual_network_id" {
  type        = string
  nullable    = false
  description = "Supply the virtual network resource ID in this subscription."
}

variable "host_subnet_name" {
  type        = string
  nullable    = false
  description = "Give a delegated host subnet name of 2 to 64 letters, digits, underscores or hyphens."
}

variable "container_subnet_name" {
  type        = string
  nullable    = false
  description = "Use a separate delegated container subnet name of 2 to 64 letters, digits, underscores or hyphens."
}

variable "access_connector_id" {
  type        = string
  nullable    = false
  description = "Supply the existing managed identity access connector resource ID in this subscription."
}

variable "private_endpoint_subnet_id" {
  type        = string
  nullable    = false
  description = "Supply the private endpoint subnet ID in the deployment subscription."
}

variable "private_dns_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing privatelink.azuredatabricks.net DNS zone ID."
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
    condition     = startswith(lower(var.virtual_network_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use virtual_network_id in the deployment subscription."
  }
  validation {
    condition     = startswith(lower(var.access_connector_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use access_connector_id in the deployment subscription."
  }
  validation {
    condition     = startswith(lower(var.private_endpoint_subnet_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use private_endpoint_subnet_id in the deployment subscription."
  }
}
