locals {
  resource_prefix = "^/subscriptions/[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}/resourceGroups/[^/[:space:]?#]+/providers/"
}

variable "name" {
  description = "Name of the new private endpoint and its service connection."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,78}[a-z0-9])?$", var.name))
    error_message = "Use 1 to 80 lowercase letters, digits or internal hyphens for the endpoint name."
  }
}

variable "resource_group_name" {
  description = "Existing resource group for the endpoint."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.resource_group_name)) > 0 && var.resource_group_name == trimspace(var.resource_group_name) && !strcontains(var.resource_group_name, "/")
    error_message = "Supply an existing resource group name without surrounding spaces or a resource ID."
  }
}

variable "location" {
  description = "Region of the existing virtual network."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && var.location == trimspace(var.location)
    error_message = "Supply the virtual network region without surrounding whitespace."
  }
}

variable "subnet_id" {
  description = "Full ID of the approved subnet in the endpoint's region and subscription."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("${local.resource_prefix}Microsoft[.]Network/virtualNetworks/[^/[:space:]?#]+/subnets/[^/[:space:]?#]+$", var.subnet_id))
    error_message = "Supply a full virtual network subnet resource ID."
  }
}

variable "target" {
  description = "Supported service and the full resource ID of the existing Premium registry."
  type = object({
    service     = string
    resource_id = string
  })
  nullable = false
  validation {
    condition     = var.target.service == "container-registry" && can(regex("${local.resource_prefix}Microsoft[.]ContainerRegistry/registries/[a-zA-Z0-9]{5,50}$", var.target.resource_id))
    error_message = "Choose container-registry and provide a full registry ID, without a child resource or trailing slash."
  }
}

variable "private_dns_zone_id" {
  description = "ID of the approved existing Private Link zone for Azure Container Registry in Azure public cloud."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("${local.resource_prefix}Microsoft[.]Network/privateDnsZones/privatelink[.]azurecr[.]io$", var.private_dns_zone_id))
    error_message = "Supply the full private DNS zone ID for privatelink.azurecr.io."
  }
}

variable "ownership_confirmed" {
  description = "The network and DNS owners checked existing endpoint and record ownership. This is not approval of the connection."
  type        = bool
  nullable    = false
  validation {
    condition     = var.ownership_confirmed
    error_message = "Stop until the owners have checked this endpoint and its DNS records for conflicting writers."
  }
}

variable "tags" {
  description = "Endpoint tags including the four required GR-003 keys."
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
