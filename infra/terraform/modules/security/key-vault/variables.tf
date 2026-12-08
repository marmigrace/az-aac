variable "name" {
  description = "Globally unique vault name."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9-]{1,22}[a-zA-Z0-9]$", var.name)) && !strcontains(var.name, "--")
    error_message = "Vault name must be 3-24 letters, numbers or hyphens, starting with a letter, not ending with a hyphen and without consecutive hyphens."
  }
}

variable "parent_id" {
  description = "Resource ID of an existing resource group."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^/subscriptions/[^/ ]+/resourceGroups/[^/]+$", var.parent_id))
    error_message = "Provide the resource ID of an existing resource group."
  }
}

variable "location" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && var.location == trimspace(var.location)
    error_message = "Provide a region without surrounding whitespace."
  }
}

variable "tenant_id" {
  description = "Microsoft Entra tenant that authenticates requests to the vault."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-f]{8}-([0-9a-f]{4}-){3}[0-9a-f]{12}$", var.tenant_id))
    error_message = "Provide the tenant ID as a lowercase GUID."
  }
}

variable "tags" {
  type     = map(string)
  nullable = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 requires nonblank cost_centre, owner, environment and data_classification tags."
  }
}

variable "private_endpoint_subnet_id" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("/virtualNetworks/[^/]+/subnets/[^/ ]+$", var.private_endpoint_subnet_id))
    error_message = "Provide the resource ID of a subnet."
  }
}

variable "private_dns_zone_id" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("/privateDnsZones/[^/ ]+$", var.private_dns_zone_id))
    error_message = "Provide the resource ID of a private DNS zone."
  }
}

variable "sku_name" {
  description = "standard or premium. Premium adds HSM-protected keys."
  type        = string
  default     = "standard"
  nullable    = false
  validation {
    condition     = contains(["standard", "premium"], var.sku_name)
    error_message = "Use standard or premium."
  }
}

variable "soft_delete_retention_days" {
  description = "Days that deleted vaults and objects can be recovered. Cannot be changed after the vault is created."
  type        = number
  default     = 90
  nullable    = false
  validation {
    condition     = var.soft_delete_retention_days == floor(var.soft_delete_retention_days) && var.soft_delete_retention_days >= 7 && var.soft_delete_retention_days <= 90
    error_message = "Use a whole number from 7 to 90."
  }
}

variable "purge_protection" {
  description = "Stops anyone purging the deleted vault or its objects before retention ends. WARNING: once enabled it cannot be disabled. Set false only for a throwaway test vault."
  type        = bool
  default     = true
  nullable    = false
}

variable "trusted_service_access_enabled" {
  description = "Let trusted Microsoft services bypass the vault firewall, even with public access disabled. Enable only with an approved exception."
  type        = bool
  default     = false
  nullable    = false
}

variable "diagnostic_settings" {
  description = "Send logs and metrics to Log Analytics. Empty creates none."
  type = map(object({
    name                        = optional(string)
    log_categories              = optional(set(string), [])
    log_groups                  = optional(set(string), ["allLogs"])
    metric_categories           = optional(set(string), ["AllMetrics"])
    workspace_resource_id       = optional(string)
    storage_account_resource_id = optional(string)
  }))
  default  = {}
  nullable = false
  validation {
    condition     = alltrue([for s in values(var.diagnostic_settings) : length(s.log_categories) == 0 || length(s.log_groups) == 0])
    error_message = "Use log_categories or log_groups, not both. To use log_categories, set log_groups = []."
  }
}

variable "lock" {
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = null
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "Only CanNotDelete is supported."
  }
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}
