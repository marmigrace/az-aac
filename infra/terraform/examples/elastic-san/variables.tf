variable "name" {
  type        = string
  nullable    = false
  description = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
}

variable "resource_group_name" {
  type        = string
  nullable    = false
  description = "Use the existing endpoint resource group."
}

variable "location" {
  type        = string
  nullable    = false
  description = "Supply the endpoint subnet region code in lower case."
}

variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Tag the private endpoint with cost_centre, environment, owner and data_classification. Keep tag keys unique regardless of case."
}

variable "elastic_san_id" {
  type        = string
  default     = null
  description = "Use the existing private Elastic SAN resource ID in this subscription."
}

variable "transport_exception_ref" {
  type        = string
  nullable    = false
  description = "Give a signed GR-002 exception reference of 4 to 64 letters, digits, dots, dashes or underscores."
}

variable "private_san_review_ref" {
  type        = string
  nullable    = false
  description = "Give a private SAN verification reference of 4 to 64 letters, digits, dots, dashes or underscores."
}

variable "private_endpoint_subnet_id" {
  type        = string
  nullable    = false
  description = "Supply the private endpoint subnet ID in the deployment subscription."
}

variable "private_dns_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing privatelink.blob.core.windows.net DNS zone ID."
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
    condition     = var.elastic_san_id == null ? true : startswith(lower(var.elastic_san_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use elastic_san_id in the deployment subscription."
  }
  validation {
    condition     = startswith(lower(var.private_endpoint_subnet_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use private_endpoint_subnet_id in the deployment subscription."
  }
}

variable "managed_san" {
  description = "Create a private Premium_ZRS SAN and new volumes in the endpoint group instead of attaching to an existing SAN. Volume names are stable keys."
  type = object({
    name              = string
    base_size_tib     = number
    extended_size_tib = optional(number, 0)
    volumes_gib       = map(number)
  })
  default = null
}
