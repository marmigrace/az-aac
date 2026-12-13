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
  description = "Approved Workspace region. Check residency for discovery data and reports."
  type        = string
  nullable    = false
  validation {
    condition     = contains(["eastus2", "westus2", "westcentralus", "northeurope", "swedencentral", "uksouth", "japaneast"], var.location)
    error_message = "Use a reviewed Workspace region. Check supported regions and data residency before deployment."
  }
}

variable "tags" {
  description = "Use environment=test with owner, cost_centre and data_classification."
  type        = map(string)
  nullable    = false
  validation {
    condition     = length(var.tags) <= 50 && length(distinct([for k in keys(var.tags) : lower(k)])) == length(var.tags) && alltrue([for k in ["cost_centre", "owner", "environment", "data_classification"] : try(trimspace(var.tags[k]) != "", false)]) && alltrue([for k, v in var.tags : try(trimspace(k) == k && length(k) > 0 && length(k) <= 512 && length(v) <= 256 && !can(regex("[<>%&?/:]", k)), false)]) && try(var.tags["environment"] == "test", false)
    error_message = "Provide unique required tags and environment set to test."
  }
}

variable "isolated_group_confirmed" {
  description = "Confirm the entire deployment group is a dedicated test scope with no shared or production resources."
  type        = bool
  nullable    = false
}
