variable "endpoints" {
  type        = object({ primary = string, secondary = string })
  description = "Two distinct, approved public endpoint host names, without a scheme, port or trailing dot."
  nullable    = false
}

variable "name" {
  type        = string
  description = "Resource name. Use the documented service naming convention."
  nullable    = false
}

variable "probe_path" {
  type        = string
  description = "Uncached HTTPS readiness path on both endpoint hosts, without query parameters."
  nullable    = false
}

variable "resource_group_name" {
  type        = string
  description = "Existing resource group in the target subscription."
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
