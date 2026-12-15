variable "host_subnet_id" {
  type        = string
  description = "Expected subnet resource ID for the externally managed session hosts."
  nullable    = false
}

variable "location" {
  type        = string
  description = "Approved Azure region for this service."
  nullable    = false
}

variable "max_sessions" {
  type        = number
  description = "Tested concurrent session limit for each equally sized host."
  nullable    = false
}

variable "name" {
  type        = string
  description = "Resource name. Use the documented service naming convention."
  nullable    = false
}

variable "required_sessions" {
  type        = number
  description = "Peak concurrent demand to support after losing one host."
  nullable    = false
}

variable "resource_group_name" {
  type        = string
  description = "Existing resource group in the target subscription."
  nullable    = false
}

variable "session_host_ids" {
  type        = list(string)
  description = "Resource IDs of distinct existing session host VMs for the registration team."
  nullable    = false
}

variable "subscription_id" {
  type        = string
  description = "Target subscription ID supplied outside source control."
  nullable    = false

  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id))
    error_message = "Provide a subscription ID in GUID format."
  }
}

variable "tags" {
  type        = map(string)
  description = "Cost allocation, owner, environment and classification. Additional tags must be unique regardless of case."
  nullable    = false
}
