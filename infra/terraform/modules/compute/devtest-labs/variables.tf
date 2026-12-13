variable "name" {
  description = "Existing lab name using the profile naming rule of 3 to 32 lowercase letters, digits or internal hyphens."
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

variable "shutdown_utc" {
  description = "24-hour UTC time as HHMM, from 0000 to 2359."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^([01][0-9]|2[0-3])[0-5][0-9]$", var.shutdown_utc))
    error_message = "Check shutdown_utc against the input limits in the module README."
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
