variable "admin_username" {
  description = "Named local bootstrap operator, subject to privilege review."
  type        = string
  nullable    = false
}

variable "capacity" {
  description = "Operator-approved bounds and desired count. The candidate ceiling is 100."
  type = object({
    minimum = number
    desired = number
    maximum = number
  })
  nullable = false
}

variable "identity_id" {
  description = "Resource ID of the existing user-assigned managed identity."
  type        = string
  nullable    = false
}

variable "image_version" {
  description = "Exact Ubuntu 22.04 Gen2 Marketplace version approved for this region."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Approved Azure region code in lowercase."
  type        = string
  nullable    = false
}

variable "name" {
  description = "Lowercase resource name, 3 to 50 letters, digits or hyphens."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Existing resource group in the deployment subscription."
  type        = string
  nullable    = false
}

variable "size" {
  description = "Supported x64 size with encryption at host."
  type        = string
  nullable    = false
}

variable "ssh_public_key" {
  description = "One Ed25519 public key without a comment. Never pass a private key."
  type        = string
  nullable    = false
}

variable "subnet_id" {
  description = "Resource ID of the existing approved subnet."
  type        = string
  nullable    = false
}

variable "subscription_id" {
  description = "Subscription ID for this example, supplied privately."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}$", var.subscription_id))
    error_message = "Supply a valid subscription UUID."
  }
}

variable "tags" {
  description = "Approved resource tags including the four GR-003 keys."
  type        = map(string)
  nullable    = false
}

variable "zones" {
  description = "Two or three supported logical zones."
  type        = list(string)
  nullable    = false
}
