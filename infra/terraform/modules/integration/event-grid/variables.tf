variable "name" {
  description = "Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,30}[a-z0-9]$", var.name))
    error_message = "Check name against the input limits in the module README."
  }
}

variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-zA-Z0-9_()-][a-zA-Z0-9_.()-]{0,88}[a-zA-Z0-9_()-]$", var.resource_group_name))
    error_message = "Check resource_group_name against the input limits in the module README."
  }
}

variable "location" {
  description = "Approved lower-case region code without spaces."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,29}$", var.location))
    error_message = "Check location against the input limits in the module README."
  }
}

variable "topic_name" {
  description = "Namespace topic name, 3 to 32 lowercase letters, digits or internal hyphens, starting with a letter."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,30}[a-z0-9]$", var.topic_name))
    error_message = "Check topic_name against the input limits in the module README."
  }
}

variable "capacity" {
  description = "Requested throughput units, 1 to 40 subject to quota."
  type        = number
  nullable    = false

  validation {
    condition     = floor(var.capacity) == var.capacity && var.capacity >= 1 && var.capacity <= 40
    error_message = "Check capacity against the input limits in the module README."
  }
}

variable "retention_days" {
  description = "Topic retention, 1 to 7 whole days."
  type        = number
  nullable    = false

  validation {
    condition     = floor(var.retention_days) == var.retention_days && var.retention_days >= 1 && var.retention_days <= 7
    error_message = "Check retention_days against the input limits in the module README."
  }
}

variable "tags" {
  description = "Approved non-blank tags including owner, cost_centre, environment and data_classification."
  type        = map(string)
  nullable    = false

  validation {
    condition = length(var.tags) <= 50 && length(distinct([for k in keys(var.tags) : lower(k)])) == length(var.tags) && alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(trimspace(var.tags[key]) != "", false)
      ]) && alltrue([for k, v in var.tags : try(
        trimspace(k) == k && length(k) > 0 && length(k) <= 512 && !can(regex("[<>%&?/:]", k)) &&
        trimspace(v) != "" && length(v) <= 256, false
    )])
    error_message = "Check tags against the input limits in the module README."
  }
}
