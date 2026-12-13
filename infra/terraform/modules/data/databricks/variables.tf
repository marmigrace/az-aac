variable "name" {
  type        = string
  nullable    = false
  description = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,23}$", var.name))
    error_message = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
  }
}

variable "resource_group_name" {
  type        = string
  nullable    = false
  description = "Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens."
  validation {
    condition     = can(regex("^[A-Za-z0-9_-]{1,90}$", var.resource_group_name))
    error_message = "Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens."
  }
}

variable "location" {
  type        = string
  nullable    = false
  description = "Supply an approved Azure region code in lower case."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,39}$", var.location))
    error_message = "Supply an approved Azure region code in lower case."
  }
}

variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
  validation {
    condition     = alltrue([for key in ["cost_centre", "environment", "owner", "data_classification"] : try(trimspace(var.tags[key]) != "", false)]) && length(distinct([for key in keys(var.tags) : lower(key)])) == length(var.tags) && alltrue([for k, v in var.tags : try(trimspace(k) == k && k != "" && trimspace(v) != "", false)])
    error_message = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
  }
}

variable "virtual_network_id" {
  type        = string
  nullable    = false
  description = "Supply the virtual network resource ID in this subscription."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+$", var.virtual_network_id))
    error_message = "Supply the virtual network resource ID in this subscription."
  }
}

variable "host_subnet_name" {
  type        = string
  nullable    = false
  description = "Give a delegated host subnet name of 2 to 64 letters, digits, underscores or hyphens."
  validation {
    condition     = can(regex("^[A-Za-z][A-Za-z0-9_-]{1,63}$", var.host_subnet_name))
    error_message = "Give a delegated host subnet name of 2 to 64 letters, digits, underscores or hyphens."
  }
}

variable "container_subnet_name" {
  type        = string
  nullable    = false
  description = "Use a separate delegated container subnet name of 2 to 64 letters, digits, underscores or hyphens."
  validation {
    condition     = can(regex("^[A-Za-z][A-Za-z0-9_-]{1,63}$", var.container_subnet_name)) && lower(var.container_subnet_name) != lower(var.host_subnet_name)
    error_message = "Use a separate delegated container subnet name of 2 to 64 letters, digits, underscores or hyphens."
  }
}

variable "access_connector_id" {
  type        = string
  nullable    = false
  description = "Supply the existing managed identity access connector resource ID in this subscription."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Databricks/accessConnectors/[a-z0-9_.-]+$", var.access_connector_id))
    error_message = "Supply the existing managed identity access connector resource ID in this subscription."
  }
}

variable "private_endpoint_subnet_id" {
  type        = string
  nullable    = false
  description = "Supply the private endpoint subnet ID in the deployment subscription."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.private_endpoint_subnet_id)) && !contains([for s in [var.host_subnet_name, var.container_subnet_name] : lower("${var.virtual_network_id}/subnets/${s}")], lower(var.private_endpoint_subnet_id))
    error_message = "Supply the private endpoint subnet ID in the deployment subscription."
  }
}

variable "private_dns_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing privatelink.azuredatabricks.net DNS zone ID."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/privateDnsZones/privatelink[.]azuredatabricks[.]net$", var.private_dns_zone_id))
    error_message = "Supply the existing privatelink.azuredatabricks.net DNS zone ID."
  }
}
