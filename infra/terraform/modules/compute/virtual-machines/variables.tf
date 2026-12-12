variable "admin_username" {
  description = "Named local bootstrap operator, subject to privilege review."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9_-]{0,30}$", var.admin_username)) && !contains(["admin", "administrator", "guest", "root", "user", "test", "ubuntu"], var.admin_username)
    error_message = "Use a named bootstrap administrator without a reserved or generic login."
  }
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

variable "image_version" {
  description = "Exact Ubuntu 22.04 Gen2 Marketplace version approved for this region."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^22[.]04[.][0-9]+$", var.image_version))
    error_message = "Pin the numeric 22.04 release version, never latest."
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

variable "network_interface_id" {
  description = "Resource ID of an existing same-subscription private network interface."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[^/[:space:]]+/providers/Microsoft[.]Network/networkInterfaces/[^/[:space:]]+$", var.network_interface_id))
    error_message = "Supply a network interface resource ID."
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

variable "size" {
  description = "Supported x64 size with encryption at host."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^Standard_[a-zA-Z0-9_-]+$", var.size))
    error_message = "Supply a Standard size with a supported security profile."
  }
}

variable "ssh_public_key" {
  description = "One Ed25519 public key without a comment. Never pass a private key."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAI[A-Za-z0-9+/]{43}$", var.ssh_public_key))
    error_message = "Supply a single Ed25519 public key without a comment or newline."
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

variable "zone" {
  description = "Logical zone supporting this size and security profile."
  type        = string
  nullable    = false

  validation {
    condition     = contains(["1", "2", "3"], var.zone)
    error_message = "Select zone 1, 2 or 3."
  }
}
