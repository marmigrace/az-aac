variable "backup_retention_days" {
  type        = number
  description = "Point-in-time restore window approved by the data owner."
  nullable    = false

  validation {
    condition     = var.backup_retention_days == floor(var.backup_retention_days) && var.backup_retention_days >= 7 && var.backup_retention_days <= 35
    error_message = "This variant accepts 7 to 35 whole days."
  }
}

variable "database_name" {
  type        = string
  description = "Name of the new user database."
  nullable    = false

  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_-]{0,127}$", var.database_name)) && !contains(["master", "tempdb", "model", "msdb"], lower(var.database_name))
    error_message = "Use a non-system name of up to 128 letters, digits, underscores and hyphens, starting with a letter or digit."
  }
}

variable "entra_administrator" {
  type = object({
    login_username = string
    object_id      = string
    tenant_id      = string
  })
  description = "Approved Entra administrator group. Verify group type and membership separately."
  nullable    = false

  validation {
    condition = (
      try(length(trimspace(var.entra_administrator.login_username)) > 0, false) &&
      can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.entra_administrator.object_id)) &&
      can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.entra_administrator.tenant_id))
    )
    error_message = "Supply the group name and valid object and tenant GUIDs."
  }
}

variable "location" {
  type        = string
  description = "Azure public cloud region in short form."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,30}$", var.location))
    error_message = "Use a lower-case Azure region code without spaces."
  }
}

variable "log_analytics_workspace_id" {
  type        = string
  description = "Resource ID of the approved destination for diagnostic settings."
  nullable    = false

  validation {
    condition     = can(regex("^(?i)/subscriptions/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]OperationalInsights/workspaces/[^/ ]+$", var.log_analytics_workspace_id))
    error_message = "Supply a Log Analytics workspace resource ID."
  }
}

variable "private_dns_zone_id" {
  type        = string
  description = "Resource ID of the existing SQL Database Private Link zone."
  nullable    = false

  validation {
    condition     = can(regex("^(?i)/subscriptions/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/privateDnsZones/privatelink[.]database[.]windows[.]net$", var.private_dns_zone_id))
    error_message = "Supply the privatelink.database.windows.net zone resource ID."
  }
}

variable "private_endpoint_subnet_id" {
  type        = string
  description = "Resource ID of the existing private endpoint subnet in this region."
  nullable    = false

  validation {
    condition     = can(regex("^(?i)/subscriptions/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/virtualNetworks/[^/ ]+/subnets/[^/ ]+$", var.private_endpoint_subnet_id))
    error_message = "Supply a subnet resource ID."
  }
}

variable "resource_group_name" {
  type        = string
  description = "Existing resource group for this workload."
  nullable    = false

  validation {
    condition     = can(regex("^[A-Za-z0-9_().-]{1,90}$", var.resource_group_name)) && !endswith(var.resource_group_name, ".")
    error_message = "Use 1 to 90 letters, digits, underscores, parentheses, dots or hyphens. Omit a trailing dot."
  }
}

variable "server_name" {
  type        = string
  description = "Globally unique logical server name without a domain."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.server_name))
    error_message = "Use up to 63 lower-case letters, digits or hyphens with no leading or trailing hyphen."
  }
}

variable "tags" {
  type        = map(string)
  description = "Cost, ownership, environment and classification tags for all taggable resources."
  nullable    = false

  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "Provide non-blank cost_centre, owner, environment and data_classification tags."
  }
}
