variable "location" {
  description = "Supply an Azure public cloud region code in lower case."
  type        = string
  nullable    = false
}

variable "log_analytics_workspace_id" {
  description = "Use the full resource ID of the destination Log Analytics workspace."
  type        = string
  nullable    = false
}

variable "name" {
  description = "Use 1 to 50 lower-case letters, digits or hyphens. Start with a letter and end with a letter or digit."
  type        = string
  nullable    = false
}

variable "publisher_email" {
  description = "Supply a monitored publisher email address of up to 100 characters."
  type        = string
  nullable    = false
}

variable "publisher_name" {
  description = "Supply the publisher display name, up to 100 characters."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Provide an existing resource group name without a trailing dot."
  type        = string
  nullable    = false
}

variable "subnet_id" {
  description = "Supply the full subnet resource ID."
  type        = string
  nullable    = false
}

variable "subscription_id" {
  description = "Use the approved Azure subscription GUID."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id))
    error_message = "Use the approved Azure subscription GUID."
  }

  validation {
    condition     = startswith(lower(var.subnet_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use a subnet in the API Management subscription."
  }
}

variable "tags" {
  description = "Supply non-blank cost_centre, environment, owner and data_classification tags. Only dev and test environments are supported."
  type        = map(string)
  nullable    = false
}
