variable "subscription_id" {
  description = "Deployment subscription UUID."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}$", var.subscription_id))
    error_message = "Use a valid subscription UUID."
  }
}

variable "name" {
  description = "Automation account name, 6 to 32 lowercase letters, digits or internal hyphens."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Approved lower-case region code without spaces."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Approved non-blank tags including owner, cost_centre, environment and data_classification."
  type        = map(string)
  nullable    = false
}
