variable "subscription_id" {
  type     = string
  nullable = false
}

variable "name" {
  type     = string
  nullable = false
}

variable "resource_group_name" {
  type     = string
  nullable = false
}

variable "location" {
  type     = string
  nullable = false
}

variable "tags" {
  type     = map(string)
  nullable = false
}

variable "private_endpoint_subnet_id" {
  type     = string
  nullable = false
}

variable "private_dns_zone_id" {
  type     = string
  nullable = false
}

variable "log_analytics_workspace_id" {
  type     = string
  nullable = false
}

# Optional. Defaults match the module, which also validates the values.

variable "account_replication_type" {
  description = "ZRS or GZRS."
  type        = string
  default     = "ZRS"
  nullable    = false
}

variable "soft_delete_retention_days" {
  type     = number
  default  = 7
  nullable = false
}

variable "version_retention_days" {
  type     = number
  default  = 90
  nullable = false
}

variable "trusted_service_access_enabled" {
  description = "Enable only with an approved exception."
  type        = bool
  default     = false
  nullable    = false
}

variable "defender_for_storage_enabled" {
  description = "Set false only in a non-production environment where the security owner accepts the risk."
  type        = bool
  default     = true
  nullable    = false
}

variable "lock" {
  description = "BLOB-STD-006: a CanNotDelete lock on the account. Omit it to get the lock. Set it to null only with an approved exception."
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = {
    kind = "CanNotDelete"
  }
}
