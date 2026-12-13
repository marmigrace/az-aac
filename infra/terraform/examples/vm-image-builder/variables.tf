variable "subscription_id" {
  description = "Deployment subscription UUID."
  type        = string
  nullable    = false

  validation {
    condition = (
      can(regex("^[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}$", var.subscription_id)) &&
      startswith(lower(var.identity_id), "/subscriptions/${lower(var.subscription_id)}/") &&
      startswith(lower(var.build_subnet_id), "/subscriptions/${lower(var.subscription_id)}/") &&
      startswith(lower(var.container_subnet_id), "/subscriptions/${lower(var.subscription_id)}/") &&
      startswith(lower(var.candidate_image_id), "/subscriptions/${lower(var.subscription_id)}/")
    )
    error_message = "Use a valid subscription UUID matching all supplied resource IDs."
  }
}

variable "name" {
  description = "Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Approved lower-case region code without spaces."
  type        = string
  nullable    = false
}

variable "identity_id" {
  description = "Resource ID of the existing user-assigned managed identity."
  type        = string
  nullable    = false
}

variable "build_subnet_id" {
  description = "Existing private subnet resource ID for the build VM."
  type        = string
  nullable    = false
}

variable "container_subnet_id" {
  description = "Separate delegated subnet ID on the same network for the build container."
  type        = string
  nullable    = false
}

variable "candidate_image_id" {
  description = "Existing candidate gallery image definition ID without a version."
  type        = string
  nullable    = false
}

variable "image_version" {
  description = "Pinned Ubuntu 22.04 Gen2 Marketplace version, three numeric components."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Approved non-blank tags including owner, cost_centre, environment and data_classification."
  type        = map(string)
  nullable    = false
}
