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

variable "topic_name" {
  description = "Namespace topic name, 3 to 32 lowercase letters, digits or internal hyphens, starting with a letter."
  type        = string
  nullable    = false
}

variable "capacity" {
  description = "Requested throughput units, 1 to 40 subject to quota."
  type        = number
  nullable    = false
}

variable "retention_days" {
  description = "Topic retention, 1 to 7 whole days."
  type        = number
  nullable    = false
}

variable "tags" {
  description = "Approved non-blank tags including owner, cost_centre, environment and data_classification."
  type        = map(string)
  nullable    = false
}
