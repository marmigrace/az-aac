variable "bypass_approval_reference" {
  description = "Non-secret reference to the GR-001 exception for trusted registry services."
  type        = string
  nullable    = false
}

variable "identity_id" {
  description = "Resource ID of the existing user-assigned managed identity."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[^/[:space:]]+/providers/Microsoft[.]ManagedIdentity/userAssignedIdentities/[^/[:space:]]+$", var.identity_id))
    error_message = "Supply a user-assigned managed identity resource ID."
  }
}

variable "image_digest" {
  description = "Approved Linux image digest including sha256 prefix."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.image_digest))
    error_message = "Supply the sha256 prefix and exactly 64 lowercase hexadecimal characters."
  }
}

variable "location" {
  description = "Approved Azure region code in lowercase."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9]+$", var.location))
    error_message = "Use a lowercase region code without spaces."
  }
}

variable "name" {
  description = "Lowercase resource name, 3 to 50 letters, digits or hyphens."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,48}[a-z0-9]$", var.name)) && !strcontains(var.name, "--")
    error_message = "Use 3 to 50 lowercase characters, start with a letter and omit adjacent or trailing hyphens."
  }
}

variable "registry_server" {
  description = "Approved Azure Container Registry login server without a scheme or path."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{3,61}[a-z0-9][.]azurecr[.]io$", var.registry_server))
    error_message = "Use the approved public-cloud Azure Container Registry login hostname."
  }
}

variable "repository" {
  description = "Lowercase repository path without a tag or registry host."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]+([._/-][a-z0-9]+)*$", var.repository))
    error_message = "Use a repository path with lowercase segments and no tag or digest."
  }
}

variable "resource_group_name" {
  description = "Existing resource group in the deployment subscription."
  type        = string
  nullable    = false

  validation {
    condition     = length(trimspace(var.resource_group_name)) > 0
    error_message = "Supply the resource group name."
  }
}

variable "subnet_id" {
  description = "Resource ID of the existing approved subnet."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[^/[:space:]]+/providers/Microsoft[.]Network/virtualNetworks/[^/[:space:]]+/subnets/[^/[:space:]]+$", var.subnet_id))
    error_message = "Supply a subnet resource ID."
  }
}

variable "support_reference" {
  description = "Non-secret review reference for the AzureRM private managed identity support conflict."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Approved resource tags including the four GR-003 keys."
  type        = map(string)
  nullable    = false

  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "Supply non-blank cost_centre, owner, environment and data_classification tags."
  }
}
