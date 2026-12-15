variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
}

variable "virtual_machine_id" {
  type        = string
  default     = null
  description = "Choose either an existing private Windows SQL Server VM ID or a new Linux host."
}

variable "licence_review_ref" {
  type        = string
  nullable    = false
  description = "Give an engine and host licence review reference of 4 to 64 letters, digits, dots, dashes or underscores."
}

variable "subscription_id" {
  type        = string
  nullable    = false
  description = "Use the approved deployment subscription ID."
  validation {
    condition     = can(regex("(?i)^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$", var.subscription_id))
    error_message = "Supply a subscription GUID."
  }
  validation {
    condition     = var.virtual_machine_id != null ? startswith(lower(var.virtual_machine_id), "/subscriptions/${lower(var.subscription_id)}/") : try(alltrue([for id in [var.host.subnet_id, var.host.image_version_id, var.host.identity_id] : startswith(lower(id), "/subscriptions/${lower(var.subscription_id)}/")]), false)
    error_message = "Use the existing VM or all host dependencies in the deployment subscription."
  }
}
