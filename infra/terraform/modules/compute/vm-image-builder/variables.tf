variable "name" {
  description = "Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,30}[a-z0-9]$", var.name))
    error_message = "Check name against the input limits in the module README."
  }
}

variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-zA-Z0-9_()-][a-zA-Z0-9_.()-]{0,88}[a-zA-Z0-9_()-]$", var.resource_group_name))
    error_message = "Check resource_group_name against the input limits in the module README."
  }
}

variable "location" {
  description = "Approved lower-case region code without spaces."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,29}$", var.location))
    error_message = "Check location against the input limits in the module README."
  }
}

variable "identity_id" {
  description = "Resource ID of the existing user-assigned managed identity."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]ManagedIdentity/userAssignedIdentities/[a-z0-9_.-]+$", var.identity_id))
    error_message = "Check identity_id against the input limits in the module README."
  }
}

variable "build_subnet_id" {
  description = "Existing private subnet resource ID for the build VM."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.build_subnet_id))
    error_message = "Check build_subnet_id against the input limits in the module README."
  }
}

variable "container_subnet_id" {
  description = "Separate delegated subnet ID on the same network for the build container."
  type        = string
  nullable    = false

  validation {
    condition = can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.container_subnet_id)) && (
      !can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.build_subnet_id)) || (
        lower(var.container_subnet_id) != lower(var.build_subnet_id) &&
        split("/subnets/", lower(var.container_subnet_id))[0] == split("/subnets/", lower(var.build_subnet_id))[0]
      )
    )
    error_message = "Check container_subnet_id against the input limits in the module README."
  }
}

variable "candidate_image_id" {
  description = "Existing candidate gallery image definition ID without a version."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("(?i)^/subscriptions/[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Compute/galleries/[a-z0-9_.]+/images/[a-z0-9_.-]+$", var.candidate_image_id))
    error_message = "Check candidate_image_id against the input limits in the module README."
  }
}

variable "image_version" {
  description = "Pinned Ubuntu 22.04 Gen2 Marketplace version, three numeric components."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]+[.][0-9]+[.][0-9]+$", var.image_version))
    error_message = "Check image_version against the input limits in the module README."
  }
}

variable "tags" {
  description = "Approved non-blank tags including owner, cost_centre, environment and data_classification."
  type        = map(string)
  nullable    = false

  validation {
    condition = length(var.tags) <= 50 && length(distinct([for k in keys(var.tags) : lower(k)])) == length(var.tags) && alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(trimspace(var.tags[key]) != "", false)
      ]) && alltrue([for k, v in var.tags : try(
        trimspace(k) == k && length(k) > 0 && length(k) <= 512 && !can(regex("[<>%&?/:]", k)) &&
        trimspace(v) != "" && length(v) <= 256, false
      )]) && alltrue([for k, v in var.tags :
      try(!startswith(trimspace(k), "[") && !startswith(trimspace(v), "["), false)
    ])
    error_message = "Check tags against the input limits in the module README."
  }
}
