variable "name" {
  description = "Name of the new firewall."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9]([a-zA-Z0-9._-]{0,78}[a-zA-Z0-9_])?$", var.name))
    error_message = "Use 1 to 80 letters, digits, underscores, periods or hyphens. Start with a letter or digit and end with a letter, digit or underscore."
  }
}

variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.resource_group_name)) > 0 && var.resource_group_name == trimspace(var.resource_group_name) && !strcontains(var.resource_group_name, "/")
    error_message = "Supply a group name without surrounding spaces or a resource ID."
  }
}

variable "location" {
  description = "Azure region selected by the owner."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && var.location == trimspace(var.location)
    error_message = "Supply a region without surrounding spaces."
  }
}

variable "subnet_id" {
  description = "ID of the existing dedicated AzureFirewallSubnet."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^/subscriptions/[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}/resourceGroups/[^/[:space:]?#]+/providers/Microsoft[.]Network/virtualNetworks/[^/[:space:]?#]+/subnets/AzureFirewallSubnet$", var.subnet_id))
    error_message = "Supply a full Azure resource ID of the existing dedicated AzureFirewallSubnet."
  }
}

variable "public_ip_address_id" {
  description = "ID of an available Standard static public IP address."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^/subscriptions/[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}/resourceGroups/[^/[:space:]?#]+/providers/Microsoft[.]Network/publicIPAddresses/[^/[:space:]?#]+$", var.public_ip_address_id))
    error_message = "Supply a full Azure resource ID of an available Standard static public IP address."
  }
}

variable "firewall_policy_id" {
  description = "ID of the reviewed Standard Firewall Policy."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^/subscriptions/[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}/resourceGroups/[^/[:space:]?#]+/providers/Microsoft[.]Network/firewallPolicies/[^/[:space:]?#]+$", var.firewall_policy_id))
    error_message = "Supply a full Azure resource ID of the reviewed Standard Firewall Policy."
  }
}

variable "tags" {
  description = "Cost allocation and ownership tags for this resource."
  type        = map(string)
  nullable    = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 requires nonblank cost_centre, owner, environment and data_classification tags."
  }
}
