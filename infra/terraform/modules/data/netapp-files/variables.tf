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

variable "pool_name" {
  type        = string
  nullable    = false
  description = "Use a separate pool name of 3 to 24 lower-case letters or digits. Start with a letter."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,23}$", var.pool_name))
    error_message = "Use a separate pool name of 3 to 24 lower-case letters or digits. Start with a letter."
  }
}

variable "pool_size_tib" {
  type        = number
  nullable    = false
  description = "Select a whole Premium pool capacity between 4 and 2048 TiB."
  validation {
    condition     = var.pool_size_tib >= 4 && var.pool_size_tib <= 2048 && floor(var.pool_size_tib) == var.pool_size_tib
    error_message = "Select a whole Premium pool capacity between 4 and 2048 TiB."
  }
}
