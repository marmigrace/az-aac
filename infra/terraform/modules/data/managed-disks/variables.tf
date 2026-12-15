variable "name" {
  type        = string
  nullable    = false
  description = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,23}$", var.name))
    error_message = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
  }
}

variable "resource_group_name" {
  type        = string
  nullable    = false
  description = "Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens."
  validation {
    condition     = can(regex("^[A-Za-z0-9_-]{1,90}$", var.resource_group_name))
    error_message = "Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens."
  }
}

variable "location" {
  type        = string
  nullable    = false
  description = "Supply an approved Azure region code in lower case."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,39}$", var.location))
    error_message = "Supply an approved Azure region code in lower case."
  }
}

variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
  validation {
    condition     = alltrue([for key in ["cost_centre", "environment", "owner", "data_classification"] : try(trimspace(var.tags[key]) != "", false)]) && length(distinct([for key in keys(var.tags) : lower(key)])) == length(var.tags) && alltrue([for k, v in var.tags : try(trimspace(k) == k && k != "" && trimspace(v) != "", false)])
    error_message = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
  }
}

variable "size_gib" {
  type        = number
  nullable    = false
  description = "Choose 4 to 32767 whole GiB for the new empty disk."
  validation {
    condition     = var.size_gib >= 4 && var.size_gib <= 32767 && floor(var.size_gib) == var.size_gib
    error_message = "Choose 4 to 32767 whole GiB for the new empty disk."
  }
}
