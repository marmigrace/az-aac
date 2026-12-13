variable "endpoints" {
  type        = object({ primary = string, secondary = string })
  description = "Two distinct, approved public endpoint host names, without a scheme, port or trailing dot."
  nullable    = false

  validation {
    condition = try(
      lower(var.endpoints.primary) != lower(var.endpoints.secondary) &&
      alltrue([for host in values(var.endpoints) :
        lower(host) != "${var.name}.trafficmanager.net" &&
        length(host) <= 253 && can(regex("(?i)^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?[.])+[a-z]([a-z0-9-]{0,61}[a-z0-9])?$", host))
      ]), false
    )
    error_message = "Supply distinct fully qualified DNS names, each up to 253 characters. Exclude IP addresses and the profile's own public DNS name."
  }
}

variable "name" {
  type        = string
  description = "Resource name. Use the documented service naming convention."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,61}[a-z0-9]$", var.name))
    error_message = "Use 3 to 63 lower-case letters, digits or hyphens. Start with a letter and end with a letter or digit."
  }
}

variable "probe_path" {
  type        = string
  description = "Uncached HTTPS readiness path on both endpoint hosts, without query parameters."
  nullable    = false

  validation {
    condition     = can(regex("^/[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)*/?$", var.probe_path)) && alltrue([for segment in split("/", var.probe_path) : !contains([".", ".."], segment)])
    error_message = "Provide a dedicated path such as /ready without queries or dot segments."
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
