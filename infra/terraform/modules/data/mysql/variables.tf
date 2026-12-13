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

variable "delegated_subnet_id" {
  type        = string
  nullable    = false
  description = "Use the dedicated delegated MySQL subnet in this subscription."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.delegated_subnet_id))
    error_message = "Use the dedicated delegated MySQL subnet in this subscription."
  }
}

variable "private_dns_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing private.mysql.database.azure.com DNS zone ID."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/privateDnsZones/private[.]mysql[.]database[.]azure[.]com$", var.private_dns_zone_id))
    error_message = "Supply the existing private.mysql.database.azure.com DNS zone ID."
  }
}

variable "bootstrap_login" {
  type        = string
  nullable    = false
  description = "Enter a distinct administrator name of 5 to 24 lower-case letters or digits starting with a letter."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{4,23}$", var.bootstrap_login))
    error_message = "Enter a distinct administrator name of 5 to 24 lower-case letters or digits starting with a letter."
  }
}

variable "bootstrap_password" {
  type        = string
  nullable    = false
  description = "Inject an ephemeral bootstrap secret of 16 to 32 characters from a protected secret provider."
  sensitive   = true
  ephemeral   = true
  validation {
    condition     = length(var.bootstrap_password) >= 16 && length(var.bootstrap_password) <= 32
    error_message = "Inject an ephemeral bootstrap secret of 16 to 32 characters from a protected secret provider."
  }
}

variable "password_revision" {
  type        = number
  nullable    = false
  description = "Supply a positive whole rotation revision of up to 999999."
  validation {
    condition     = var.password_revision >= 1 && var.password_revision <= 999999 && floor(var.password_revision) == var.password_revision
    error_message = "Supply a positive whole rotation revision of up to 999999."
  }
}

variable "retention_days" {
  type        = number
  nullable    = false
  description = "Select 7 to 35 whole days to cover the recovery window."
  validation {
    condition     = var.retention_days >= 7 && var.retention_days <= 35 && floor(var.retention_days) == var.retention_days
    error_message = "Select 7 to 35 whole days to cover the recovery window."
  }
}
