variable "name" {
  description = "Globally unique ACR name, 5–50 alphanumeric characters."
  type        = string
  validation {
    condition     = can(regex("^[A-Za-z0-9]{5,50}$", var.name))
    error_message = "The registry name must be 5–50 alphanumeric characters."
  }
}

variable "resource_group_name" {
  description = "Name of an existing resource group."
  type        = string
  validation {
    condition     = length(trimspace(var.resource_group_name)) > 0
    error_message = "The resource group name must not be blank."
  }
}

variable "location" {
  description = "Azure region for the registry."
  type        = string
  validation {
    condition     = length(trimspace(var.location)) > 0
    error_message = "The location must not be blank."
  }
}

variable "tags" {
  description = "Resource tags, including the four GR-003 keys with non-blank values."
  type        = map(string)
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "cost_centre, owner, environment and data_classification tags must be non-blank."
  }
}
