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

variable "plan_name" {
  description = "Name for a new Linux plan, 3 to 32 lowercase letters, digits or internal hyphens."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,30}[a-z0-9]$", var.plan_name))
    error_message = "Check plan_name against the input limits in the module README."
  }
}

variable "subnet_id" {
  description = "Existing integration subnet resource ID."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.subnet_id))
    error_message = "Check subnet_id against the input limits in the module README."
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
