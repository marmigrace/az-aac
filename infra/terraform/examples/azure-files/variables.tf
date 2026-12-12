variable "location" {
  description = "Supply an Azure public cloud region code in lower case."
  type        = string
  nullable    = false
}

variable "log_analytics_workspace_id" {
  description = "Use the full resource ID of the destination Log Analytics workspace."
  type        = string
  nullable    = false
}

variable "name" {
  description = "Use 3 to 24 lower-case letters and digits for the account."
  type        = string
  nullable    = false
}

variable "private_dns_zone_id" {
  description = "Use the private DNS zone ID for privatelink.file.core.windows.net."
  type        = string
  nullable    = false
}

variable "private_endpoint_name" {
  description = "Supply a private endpoint name of 2 to 64 characters."
  type        = string
  nullable    = false
}

variable "private_endpoint_subnet_id" {
  description = "Supply the full subnet resource ID."
  type        = string
  nullable    = false
}

variable "quota_gib" {
  description = "Enter a whole share quota from 1 to 5120 GiB."
  type        = number
  nullable    = false
}

variable "resource_group_name" {
  description = "Provide an existing resource group name without a trailing dot."
  type        = string
  nullable    = false
}

variable "share_delete_retention_days" {
  description = "Set an approved recovery window of 7 to 365 whole days."
  type        = number
  nullable    = false
  default     = 7
}

variable "share_name" {
  description = "Use 3 to 63 lower-case letters, digits or single internal hyphens."
  type        = string
  nullable    = false
}

variable "subscription_id" {
  description = "Use the approved Azure subscription GUID."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id))
    error_message = "Use the approved Azure subscription GUID."
  }
}

variable "tags" {
  description = "Supply non-blank cost_centre, environment, owner and data_classification tags."
  type        = map(string)
  nullable    = false
}
