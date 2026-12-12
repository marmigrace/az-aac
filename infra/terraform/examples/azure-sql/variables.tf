variable "backup_retention_days" {
  type        = number
  description = "Point-in-time restore window approved by the data owner."
  nullable    = false
}

variable "database_name" {
  type        = string
  description = "Name of the new user database."
  nullable    = false
}

variable "entra_administrator" {
  type = object({
    login_username = string
    object_id      = string
    tenant_id      = string
  })
  description = "Approved Entra administrator group. Verify group type and membership separately."
  nullable    = false
}

variable "location" {
  type        = string
  description = "Azure public cloud region in short form."
  nullable    = false
}

variable "log_analytics_workspace_id" {
  type        = string
  description = "Resource ID of the approved destination for diagnostic settings."
  nullable    = false
}

variable "private_dns_zone_id" {
  type        = string
  description = "Resource ID of the existing SQL Database Private Link zone."
  nullable    = false
}

variable "private_endpoint_subnet_id" {
  type        = string
  description = "Resource ID of the existing private endpoint subnet in this region."
  nullable    = false
}

variable "resource_group_name" {
  type        = string
  description = "Existing resource group for this workload."
  nullable    = false
}

variable "server_name" {
  type        = string
  description = "Globally unique logical server name without a domain."
  nullable    = false
}

variable "subscription_id" {
  type        = string
  description = "Target workload subscription for the Azure Resource Manager provider."
  nullable    = false

  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "Supply a subscription GUID."
  }
}

variable "tags" {
  type        = map(string)
  description = "Cost, ownership, environment and classification tags for all taggable resources."
  nullable    = false
}
