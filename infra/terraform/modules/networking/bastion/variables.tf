variable "name" {
  description = "New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,38}[a-z0-9]$", var.name))
    error_message = "Use 3 to 40 lower-case letters, digits or internal hyphens. Start with a letter."
  }
}

variable "resource_group_name" {
  description = "Existing group for the new resources."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9_().-]{1,90}$", var.resource_group_name)) && !endswith(var.resource_group_name, ".")
    error_message = "Use a resource group name of 1 to 90 characters without a trailing full stop."
  }
}

variable "location" {
  description = "Approved Azure region in short form. Check service and zone support before use."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,39}$", var.location))
    error_message = "Use a lower-case Azure region code without spaces."
  }
}

variable "tags" {
  description = "Tags including owner, environment, cost_centre and data_classification."
  type        = map(string)
  nullable    = false
  validation {
    condition     = length(var.tags) <= 50 && length(distinct([for k in keys(var.tags) : lower(k)])) == length(var.tags) && alltrue([for k in ["cost_centre", "owner", "environment", "data_classification"] : try(trimspace(var.tags[k]) != "", false)]) && alltrue([for k, v in var.tags : try(trimspace(k) == k && length(k) > 0 && length(k) <= 512 && length(v) <= 256 && !can(regex("[<>%&?/:]", k)), false)])
    error_message = "Supply the four nonblank required tags. Use distinct keys regardless of case and respect Azure tag limits."
  }
}

variable "virtual_network_name" {
  description = "Existing virtual network containing AzureBastionSubnet."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,38}[a-z0-9]$", var.virtual_network_name))
    error_message = "Use 3 to 40 lower-case letters, digits or internal hyphens. Start with a letter."
  }
}

variable "network_resource_group_name" {
  description = "Existing network resource group."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9_().-]{1,90}$", var.network_resource_group_name)) && !endswith(var.network_resource_group_name, ".")
    error_message = "Provide the group that owns the virtual network."
  }
}

variable "scale_units" {
  description = "Approved concurrent session capacity in whole units from 2 to 50."
  type        = number
  nullable    = false
  validation {
    condition     = var.scale_units >= 2 && var.scale_units <= 50 && floor(var.scale_units) == var.scale_units
    error_message = "Use 2 to 50 whole units."
  }
}
