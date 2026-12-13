variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
}

variable "virtual_machine_id" {
  type        = string
  nullable    = false
  description = "Supply the resource ID of an existing private Windows SQL Server VM."
}

variable "licence_review_ref" {
  type        = string
  nullable    = false
  description = "Give a PAYG licence review reference of 4 to 64 letters, digits, dots, dashes or underscores."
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
    condition     = startswith(lower(var.virtual_machine_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use virtual_machine_id in the deployment subscription."
  }
}
