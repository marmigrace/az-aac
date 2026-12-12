variable "location" {
  description = "Supply an Azure public cloud region code in lower case."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,30}$", var.location))
    error_message = "Supply an Azure public cloud region code in lower case."
  }
}

variable "log_analytics_workspace_id" {
  description = "Use the full resource ID of the destination Log Analytics workspace."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]OperationalInsights/workspaces/[^/ ]+$", var.log_analytics_workspace_id))
    error_message = "Use the full resource ID of the destination Log Analytics workspace."
  }
}

variable "name" {
  description = "Use 1 to 50 lower-case letters, digits or hyphens. Start with a letter and end with a letter or digit."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z]([a-z0-9-]{0,48}[a-z0-9])?$", var.name))
    error_message = "Use 1 to 50 lower-case letters, digits or hyphens. Start with a letter and end with a letter or digit."
  }
}

variable "publisher_email" {
  description = "Supply a monitored publisher email address of up to 100 characters."
  type        = string
  nullable    = false
  validation {
    condition     = length(var.publisher_email) <= 100 && can(regex("^[^[:space:]@]+@[^[:space:]@]+[.][^[:space:]@]+$", var.publisher_email))
    error_message = "Supply a monitored publisher email address of up to 100 characters."
  }
}

variable "publisher_name" {
  description = "Supply the publisher display name, up to 100 characters."
  type        = string
  nullable    = false
  validation {
    condition     = trimspace(var.publisher_name) != "" && can(regex("^.{1,100}$", var.publisher_name))
    error_message = "Supply the publisher display name, up to 100 characters."
  }
}

variable "resource_group_name" {
  description = "Provide an existing resource group name without a trailing dot."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[A-Za-z0-9_().-]{1,90}$", var.resource_group_name)) && !endswith(var.resource_group_name, ".")
    error_message = "Provide an existing resource group name without a trailing dot."
  }
}

variable "subnet_id" {
  description = "Supply the full subnet resource ID."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/virtualNetworks/[^/ ]+/subnets/[^/ ]+$", var.subnet_id))
    error_message = "Supply the full subnet resource ID."
  }
}

variable "tags" {
  description = "Supply non-blank cost_centre, environment, owner and data_classification tags. Only dev and test environments are supported."
  type        = map(string)
  nullable    = false
  validation {
    condition     = alltrue([for key in ["cost_centre", "environment", "owner", "data_classification"] : try(trimspace(var.tags[key]) != "", false)]) && try(contains(["dev", "test"], var.tags["environment"]), false)
    error_message = "Supply non-blank cost_centre, environment, owner and data_classification tags. Only dev and test environments are supported."
  }
}
