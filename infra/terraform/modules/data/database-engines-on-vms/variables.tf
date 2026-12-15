variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
  validation {
    condition     = alltrue([for key in ["cost_centre", "environment", "owner", "data_classification"] : try(trimspace(var.tags[key]) != "", false)]) && length(distinct([for key in keys(var.tags) : lower(key)])) == length(var.tags) && alltrue([for k, v in var.tags : try(trimspace(k) == k && k != "" && trimspace(v) != "", false)])
    error_message = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
  }
}

variable "virtual_machine_id" {
  type        = string
  default     = null
  description = "Choose either an existing private Windows SQL Server VM ID or a new Linux host."
  validation {
    condition     = var.virtual_machine_id == null ? var.host != null : var.host == null && can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Compute/virtualMachines/[a-z0-9_.-]+$", var.virtual_machine_id))
    error_message = "Choose either an existing private Windows SQL Server VM ID or a new Linux host."
  }
}

variable "licence_review_ref" {
  type        = string
  nullable    = false
  description = "Give an engine and host licence review reference of 4 to 64 letters, digits, dots, dashes or underscores."
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9._-]{3,63}$", var.licence_review_ref))
    error_message = "Give an engine and host licence review reference of 4 to 64 letters, digits, dots, dashes or underscores."
  }
}
