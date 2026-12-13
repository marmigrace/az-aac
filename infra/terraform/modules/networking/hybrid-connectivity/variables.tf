variable "gateway_subnet_id" {
  type        = string
  description = "Existing dedicated GatewaySubnet in the hub virtual network."
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[-A-Za-z0-9_.()]+/providers/Microsoft[.]Network/virtualNetworks/[-a-z0-9_.]+/subnets/GatewaySubnet$", var.gateway_subnet_id)) && endswith(var.gateway_subnet_id, "/GatewaySubnet")
    error_message = "Supply the Azure resource ID of GatewaySubnet."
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

variable "name" {
  type        = string
  description = "Resource name. Use the documented service naming convention."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,62}[a-z0-9]$", var.name))
    error_message = "Use 3 to 64 lower-case letters, digits or hyphens. Start with a letter and end with a letter or digit."
  }
}

variable "public_ip_ids" {
  type        = list(string)
  description = "Two distinct static Standard public IPv4 resource IDs in stable instance order."
  nullable    = false

  validation {
    condition = (
      length(var.public_ip_ids) == 2 &&
      length(distinct([for id in var.public_ip_ids : try(lower(id), "")])) == 2 &&
      alltrue([for id in var.public_ip_ids : can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[-A-Za-z0-9_.()]+/providers/Microsoft[.]Network/publicIPAddresses/[-a-z0-9_.]+$", id))])
    )
    error_message = "Supply two different public IP resource IDs for the active-active gateway."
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
