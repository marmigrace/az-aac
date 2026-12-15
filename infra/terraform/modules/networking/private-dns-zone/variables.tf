variable "name" {
  description = "Lowercase Private Link zone name for the target service and cloud, without a trailing dot."
  type        = string
  nullable    = false
  validation {
    condition = (
      length(var.name) <= 253 &&
      startswith(var.name, "privatelink.") &&
      alltrue([for label in split(".", var.name) : can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", label))])
    )
    error_message = "Supply a lowercase privatelink. zone with valid DNS labels, at most 253 characters in total."
  }
}

variable "resource_group_name" {
  description = "Existing resource group that will own the zone and its links."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.resource_group_name)) > 0 && var.resource_group_name == trimspace(var.resource_group_name) && !strcontains(var.resource_group_name, "/")
    error_message = "Supply the resource group name without surrounding spaces or a resource ID."
  }
}

variable "virtual_network_links" {
  description = "Map of stable link names to full virtual network resource IDs. An empty map creates no links."
  type        = map(string)
  default     = {}
  nullable    = false

  validation {
    condition = alltrue([
      for name in keys(var.virtual_network_links) : can(regex("^[a-z0-9]([a-z0-9-]{0,78}[a-z0-9])?$", name))
    ])
    error_message = "Use 1 to 80 lowercase letters, digits or internal hyphens for each link name."
  }

  validation {
    condition = alltrue([
      for id in values(var.virtual_network_links) :
      can(regex("^/subscriptions/[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}/resourceGroups/[^/[:space:]]+/providers/Microsoft[.]Network/virtualNetworks/[^/[:space:]]+$", id))
    ])
    error_message = "Each link needs a full virtual network resource ID, without a subnet or trailing slash."
  }

  validation {
    condition     = length(distinct([for id in values(var.virtual_network_links) : try(lower(id), "")])) == length(var.virtual_network_links)
    error_message = "Each virtual network can appear only once per zone, including IDs that differ only by case."
  }
}

variable "tags" {
  description = "Tags applied to the zone and each link."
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
