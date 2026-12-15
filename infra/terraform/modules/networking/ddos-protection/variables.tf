variable "name" {
  description = "New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,38}[a-z0-9]$", var.name))
    error_message = "Use 3 to 40 lower-case letters, digits or internal hyphens. Start with a letter."
  }
}

variable "resource_group_name" {
  description = "Existing group for the new resources."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9_().-]{1,90}$", var.resource_group_name)) && !endswith(var.resource_group_name, ".")
    error_message = "Use a resource group name of 1 to 90 characters without a trailing full stop."
  }
}

variable "location" {
  description = "Approved Azure region in short form. Check service and zone support before use."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,39}$", var.location))
    error_message = "Use a lower-case Azure region code without spaces."
  }
}

variable "tags" {
  description = "Tags including owner, environment, cost_centre and data_classification."
  type        = map(string)
  nullable    = false
  validation {
    condition     = length(var.tags) <= 50 && length(distinct([for k in keys(var.tags) : lower(k)])) == length(var.tags) && alltrue([for k in ["cost_centre", "owner", "environment", "data_classification"] : try(trimspace(var.tags[k]) != "", false)]) && alltrue([for k, v in var.tags : try(trimspace(k) == k && length(k) > 0 && length(k) <= 512 && length(v) <= 256 && !can(regex("[<>%&?/:]", k)), false)])
    error_message = "Supply the four nonblank required tags. Use distinct keys regardless of case and respect Azure tag limits."
  }
}

variable "action_group_id" {
  description = "Action group with a tested receiver."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[a-z0-9_().-]{1,90}/providers/Microsoft[.]Insights/actionGroups/[a-z0-9_.-]+$", var.action_group_id))
    error_message = "Use the full resource ID of the approved action group with a tested receiver."
  }
}

variable "public_ip_ids" {
  description = "Map of stable short labels to existing public IP IDs in the plan subscription."
  type        = map(string)
  nullable    = false
  validation {
    condition     = try(length(var.public_ip_ids) > 0 && length(distinct([for id in values(var.public_ip_ids) : lower(id)])) == length(var.public_ip_ids) && alltrue([for k, v in var.public_ip_ids : can(regex("^[a-z][a-z0-9-]{0,20}$", k)) && can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[a-z0-9_().-]{1,90}/providers/Microsoft[.]Network/publicIPAddresses/[a-z0-9_.-]+$", v)) && lower(split("/", v)[2]) == lower(split("/", var.action_group_id)[2])]), false)
    error_message = "Use one or more unique public IP IDs in the action group subscription. Give each a distinct lower-case label of up to 21 characters."
  }
}
