variable "subscription_id" {
  description = "Deployment subscription UUID."
  type        = string
  nullable    = false

  validation {
    condition = (
      can(regex("^[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}$", var.subscription_id)) &&
      startswith(lower(var.subnet_id), "/subscriptions/${lower(var.subscription_id)}/") &&
      startswith(lower(var.identity_id), "/subscriptions/${lower(var.subscription_id)}/")
    )
    error_message = "Use a valid subscription UUID matching all supplied resource IDs."
  }
}

variable "name" {
  description = "Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit."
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

variable "plan_name" {
  description = "Name for a new Linux plan, 3 to 32 lowercase letters, digits or internal hyphens."
  type        = string
  nullable    = false
}

variable "subnet_id" {
  description = "Existing integration subnet resource ID."
  type        = string
  nullable    = false
}

variable "identity_id" {
  description = "Resource ID of the existing user-assigned managed identity."
  type        = string
  nullable    = false
}

variable "storage_account_name" {
  description = "Existing host and package storage account in public Azure, 3 to 24 lowercase letters or digits."
  type        = string
  nullable    = false
}

variable "container_name" {
  description = "Existing package container, 3 to 63 lowercase letters, digits or single internal hyphens."
  type        = string
  nullable    = false
}

variable "maximum_instances" {
  description = "Whole number of Flex instances, 40 to 1000 subject to the regional quota."
  type        = number
  nullable    = false
}

variable "tags" {
  description = "Approved non-blank tags including owner, cost_centre, environment and data_classification."
  type        = map(string)
  nullable    = false
}
