variable "app_name" {
  type        = string
  description = "Name of the HTTP app."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z]([a-z0-9-]{0,30}[a-z0-9])?$", var.app_name)) && !strcontains(var.app_name, "--")
    error_message = "Use up to 32 lower-case letters, digits or single hyphens. Start with a letter and end with a letter or digit."
  }
}

variable "concurrent_requests" {
  type        = number
  description = "Concurrent HTTP requests per replica before scaling."
  nullable    = false

  validation {
    condition     = var.concurrent_requests == floor(var.concurrent_requests) && var.concurrent_requests >= 1 && var.concurrent_requests <= 1000
    error_message = "Choose a whole threshold from 1 to 1000."
  }
}

variable "environment_name" {
  type        = string
  description = "Name of the dedicated Container Apps environment."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{0,58}[a-z0-9]$", var.environment_name))
    error_message = "Use 2 to 60 lower-case letters, digits or hyphens. Start with a letter and end with a letter or digit."
  }
}

variable "image_digest" {
  type        = string
  description = "Approved SHA-256 digest for this release."
  nullable    = false

  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.image_digest))
    error_message = "Supply sha256: followed by 64 lower-case hexadecimal characters."
  }
}

variable "image_repository" {
  type        = string
  description = "Repository path within the registry, without a tag or digest."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]+([._/-][a-z0-9]+)*$", var.image_repository)) && length(var.image_repository) <= 200
    error_message = "Use a lower-case repository path with single separators and no tag, up to 200 characters."
  }
}

variable "infrastructure_subnet_id" {
  type        = string
  description = "Dedicated subnet delegated to Microsoft.App/environments."
  nullable    = false

  validation {
    condition     = can(regex("^(?i)/subscriptions/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/virtualNetworks/[^/ ]+/subnets/[^/ ]+$", var.infrastructure_subnet_id)) && lower(var.infrastructure_subnet_id) != lower(var.private_endpoint_subnet_id)
    error_message = "Use a separate infrastructure subnet resource ID."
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

variable "max_replicas" {
  type        = number
  description = "Maximum replicas, subject to quota and network capacity."
  default     = 10
  nullable    = false

  validation {
    condition     = var.max_replicas == floor(var.max_replicas) && var.max_replicas >= var.min_replicas && var.max_replicas <= 30
    error_message = "Use a whole maximum at least as large as the minimum and no greater than 30."
  }
}

variable "min_replicas" {
  type        = number
  description = "Minimum live replicas in this variant."
  default     = 2
  nullable    = false

  validation {
    condition     = var.min_replicas == floor(var.min_replicas) && var.min_replicas >= 2 && var.min_replicas <= 30
    error_message = "Use a whole replica floor from 2 to 30."
  }
}

variable "private_dns_zone_id" {
  type        = string
  description = "Resource ID of the existing regional Container Apps Private Link zone."
  nullable    = false

  validation {
    condition     = can(regex("^(?i)/subscriptions/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/privateDnsZones/privatelink[.]${var.location}[.]azurecontainerapps[.]io$", var.private_dns_zone_id))
    error_message = "Use the Container Apps Private Link DNS zone for this region."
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

variable "pull_identity_id" {
  type        = string
  description = "Resource ID of an existing user-assigned identity with pull permission."
  nullable    = false

  validation {
    condition     = can(regex("^(?i)/subscriptions/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]ManagedIdentity/userAssignedIdentities/[^/ ]+$", var.pull_identity_id))
    error_message = "Supply a user-assigned identity resource ID."
  }
}

variable "registry_login_server" {
  type        = string
  description = "Approved Azure Container Registry login host, without path or scheme."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{3,61}[a-z0-9][.]azurecr[.]io$", var.registry_login_server))
    error_message = "Use the lower-case private registry login server ending in .azurecr.io."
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

variable "revision_suffix" {
  type        = string
  description = "Fresh revision suffix for every release, including rollback."
  nullable    = false

  validation {
    condition     = can(regex("^[a-z]([a-z0-9-]*[a-z0-9])?$", var.revision_suffix)) && !strcontains(var.revision_suffix, "--") && length("${var.app_name}--${var.revision_suffix}") <= 64
    error_message = "Use lower-case letters, digits and single hyphens. Start with a letter and end with a letter or digit. Keep the full revision name within 64 characters."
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

variable "target_port" {
  type        = number
  description = "Application listener for authenticated traffic. The probe listener is separate."
  nullable    = false

  validation {
    condition     = var.target_port == floor(var.target_port) && var.target_port >= 1 && var.target_port <= 65535 && var.target_port != 8081
    error_message = "Use a whole port number between 1 and 65535, excluding health port 8081."
  }
}
