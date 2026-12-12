variable "admin_username" {
  description = "Named local bootstrap operator, subject to privilege review."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9_-]{0,30}$", var.admin_username)) && !contains(["admin", "administrator", "guest", "root", "user", "test", "ubuntu"], var.admin_username)
    error_message = "Use a named bootstrap administrator without a reserved or generic login."
  }
}

variable "capacity" {
  description = "Operator-approved bounds and desired count. The candidate ceiling is 100."
  type = object({
    minimum = number
    desired = number
    maximum = number
  })
  nullable = false

  validation {
    condition = try(
      alltrue([for count in values(var.capacity) : count == floor(count)]) &&
      var.capacity.minimum >= 2 &&
      var.capacity.minimum <= var.capacity.desired &&
      var.capacity.desired <= var.capacity.maximum &&
      var.capacity.maximum <= 100,
      false
    )
    error_message = "Use whole numbers with 2 <= minimum <= desired <= maximum <= 100."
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

variable "zones" {
  description = "Two or three supported logical zones."
  type        = list(string)
  nullable    = false

  validation {
    condition = length(var.zones) >= 2 && length(var.zones) <= 3 && length(distinct(var.zones)) == length(var.zones) && alltrue([
      for zone in var.zones : contains(["1", "2", "3"], zone)
    ])
    error_message = "Select two or three distinct zones from 1, 2 and 3."
  }
}
