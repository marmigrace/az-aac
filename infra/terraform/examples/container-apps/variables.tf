variable "app_name" {
  type        = string
  description = "Name of the HTTP app."
  nullable    = false
}

variable "concurrent_requests" {
  type        = number
  description = "Concurrent HTTP requests per replica before scaling."
  nullable    = false
}

variable "environment_name" {
  type        = string
  description = "Name of the dedicated Container Apps environment."
  nullable    = false
}

variable "image_digest" {
  type        = string
  description = "Approved SHA-256 digest for this release."
  nullable    = false
}

variable "image_repository" {
  type        = string
  description = "Repository path within the registry, without a tag or digest."
  nullable    = false
}

variable "infrastructure_subnet_id" {
  type        = string
  description = "Dedicated subnet delegated to Microsoft.App/environments."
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

variable "max_replicas" {
  type        = number
  description = "Maximum replicas, subject to quota and network capacity."
  default     = 10
  nullable    = false
}

variable "min_replicas" {
  type        = number
  description = "Minimum live replicas in this variant."
  default     = 2
  nullable    = false
}

variable "private_dns_zone_id" {
  type        = string
  description = "Resource ID of the existing regional Container Apps Private Link zone."
  nullable    = false
}

variable "private_endpoint_subnet_id" {
  type        = string
  description = "Resource ID of the existing private endpoint subnet in this region."
  nullable    = false
}

variable "pull_identity_id" {
  type        = string
  description = "Resource ID of an existing user-assigned identity with pull permission."
  nullable    = false
}

variable "registry_login_server" {
  type        = string
  description = "Approved Azure Container Registry login host, without path or scheme."
  nullable    = false
}

variable "resource_group_name" {
  type        = string
  description = "Existing resource group for this workload."
  nullable    = false
}

variable "revision_suffix" {
  type        = string
  description = "Fresh revision suffix for every release, including rollback."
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

variable "target_port" {
  type        = number
  description = "Application listener for authenticated traffic. The probe listener is separate."
  nullable    = false
}
