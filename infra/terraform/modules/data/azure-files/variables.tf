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
  description = "Use 3 to 24 lower-case letters and digits for the account."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z0-9]{3,24}$", var.name))
    error_message = "Use 3 to 24 lower-case letters and digits for the account."
  }
}

variable "private_dns_zone_id" {
  description = "Use the private DNS zone ID for privatelink.file.core.windows.net."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/privateDnsZones/privatelink[.]file[.]core[.]windows[.]net$", var.private_dns_zone_id))
    error_message = "Use the private DNS zone ID for privatelink.file.core.windows.net."
  }
}

variable "private_endpoint_name" {
  description = "Supply a private endpoint name of 2 to 64 characters."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9._-]{0,62}[a-zA-Z0-9_]$", var.private_endpoint_name))
    error_message = "Supply a private endpoint name of 2 to 64 characters."
  }
}

variable "private_endpoint_subnet_id" {
  description = "Supply the full subnet resource ID."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/virtualNetworks/[^/ ]+/subnets/[^/ ]+$", var.private_endpoint_subnet_id))
    error_message = "Supply the full subnet resource ID."
  }
}

variable "quota_gib" {
  description = "Enter a whole share quota from 1 to 5120 GiB."
  type        = number
  nullable    = false
  validation {
    condition     = var.quota_gib >= 1 && var.quota_gib <= 5120 && floor(var.quota_gib) == var.quota_gib
    error_message = "Enter a whole share quota from 1 to 5120 GiB."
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

variable "share_delete_retention_days" {
  description = "Set an approved recovery window of 7 to 365 whole days."
  type        = number
  nullable    = false
  default     = 7
  validation {
    condition     = var.share_delete_retention_days >= 7 && var.share_delete_retention_days <= 365 && floor(var.share_delete_retention_days) == var.share_delete_retention_days
    error_message = "Set an approved recovery window of 7 to 365 whole days."
  }
}

variable "share_name" {
  description = "Use 3 to 63 lower-case letters, digits or single internal hyphens."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$", var.share_name)) && !strcontains(var.share_name, "--")
    error_message = "Use 3 to 63 lower-case letters, digits or single internal hyphens."
  }
}

variable "tags" {
  description = "Supply non-blank cost_centre, environment, owner and data_classification tags."
  type        = map(string)
  nullable    = false
  validation {
    condition     = alltrue([for key in ["cost_centre", "environment", "owner", "data_classification"] : try(trimspace(var.tags[key]) != "", false)])
    error_message = "Supply non-blank cost_centre, environment, owner and data_classification tags."
  }
}
