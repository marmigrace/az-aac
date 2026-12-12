variable "host_subnet_id" {
  type        = string
  description = "Expected subnet resource ID for the externally managed session hosts."
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[-A-Za-z0-9_.()]+/providers/Microsoft[.]Network/virtualNetworks/[-a-z0-9_.]+/subnets/[-a-z0-9_.]+$", var.host_subnet_id)) && !contains(["gatewaysubnet", "azurefirewallsubnet", "azurefirewallmanagementsubnet", "azurebastionsubnet", "routeserversubnet"], lower(basename(var.host_subnet_id)))
    error_message = "Provide a workload subnet resource ID, excluding reserved platform subnets."
  }
}

variable "location" {
  type        = string
  description = "Approved Azure region for this service."
  nullable    = false

  validation {
    condition     = trimspace(var.location) != "" && var.location == trimspace(var.location)
    error_message = "Provide a nonblank Azure location without surrounding whitespace."
  }
}

variable "max_sessions" {
  type        = number
  description = "Tested concurrent session limit for each equally sized host."
  nullable    = false

  validation {
    condition     = floor(var.max_sessions) == var.max_sessions && var.max_sessions >= 1 && var.max_sessions <= 999999
    error_message = "Provide a whole number of sessions per host from 1 to 999999."
  }
}

variable "name" {
  type        = string
  description = "Resource name. Use the documented service naming convention."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,46}[a-z0-9]$", var.name))
    error_message = "Use 3 to 48 lower-case letters, digits or hyphens. Start with a letter and end with a letter or digit."
  }
}

variable "required_sessions" {
  type        = number
  description = "Peak concurrent demand to support after losing one host."
  nullable    = false

  validation {
    condition = (
      floor(var.required_sessions) == var.required_sessions && var.required_sessions >= 1 &&
      var.required_sessions <= (length(var.session_host_ids) - 1) * var.max_sessions
    )
    error_message = "Provide positive whole-session demand within the remaining capacity after one host fails."
  }
}

variable "resource_group_name" {
  type        = string
  description = "Existing resource group in the target subscription."
  nullable    = false

  validation {
    condition     = can(regex("^[-A-Za-z0-9_.()]{1,89}[-A-Za-z0-9_()]$|^[A-Za-z0-9]$", var.resource_group_name))
    error_message = "Supply a resource group name of at most 90 characters without a trailing full stop."
  }
}

variable "session_host_ids" {
  type        = list(string)
  description = "Resource IDs of distinct existing session host VMs for the registration team."
  nullable    = false

  validation {
    condition = (
      length(var.session_host_ids) >= 2 &&
      length(distinct([for id in var.session_host_ids : try(lower(id), "")])) == length(var.session_host_ids) &&
      alltrue([for id in var.session_host_ids : can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[-A-Za-z0-9_.()]+/providers/Microsoft[.]Compute/virtualMachines/[-a-z0-9_.]+$", id))])
    )
    error_message = "Provide two or more distinct virtual machine resource IDs."
  }
}

variable "tags" {
  type        = map(string)
  description = "Cost allocation, owner, environment and classification. Additional tags must be unique regardless of case."
  nullable    = false

  validation {
    condition = (
      length(distinct([for key in keys(var.tags) : lower(key)])) == length(var.tags) &&
      alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(trimspace(var.tags[key]) != "", false)])
    )
    error_message = "Provide cost_centre, owner, environment and data_classification with nonblank values. Keys must be unique regardless of case."
  }
}
