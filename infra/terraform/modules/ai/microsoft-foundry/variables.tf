variable "location" {
  description = "Approved Azure region code."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9]+$", var.location))
    error_message = "Check the documented format for location."
  }
}

variable "model" {
  description = "Explicit opt-in to a chargeable, approved OpenAI Standard deployment. Leave null to omit it."
  type        = object({ deployment_name = string, name = string, version = string, capacity = number, rai_policy_name = string })
  default     = null
  validation {
    condition = var.model == null ? true : try(
      var.model.capacity >= 1 && floor(var.model.capacity) == var.model.capacity &&
      can(regex("^[A-Za-z0-9][A-Za-z0-9_-]{0,62}$", var.model.deployment_name)) &&
      alltrue([for item in [var.model.name, var.model.version, var.model.rai_policy_name] : can(regex("^[A-Za-z0-9][A-Za-z0-9._-]*$", item))]),
      false
    )
    error_message = "Supply an explicit model, version, deployment, reviewed safety policy and positive whole capacity units."
  }
}

variable "name" {
  description = "Unique service name and DNS label."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,61}[a-z0-9]$", var.name)) && !strcontains(var.name, "--")
    error_message = "Use 3 to 63 lower-case letters, digits and single interior hyphens. Start with a letter."
  }
}

variable "project_name" {
  description = "Project in this account."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_-]{1,63}$", var.project_name))
    error_message = "Check the documented format for project_name."
  }
}

variable "resource_group_name" {
  description = "Existing, dedicated resource group."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9_-]{1,90}$", var.resource_group_name))
    error_message = "Check the documented format for resource_group_name."
  }
}

variable "tags" {
  description = "Approved allocation and classification values."
  type        = map(string)
  nullable    = false
  validation {
    condition     = alltrue([for k in ["owner", "cost_centre", "environment", "data_classification"] : try(trimspace(var.tags[k]) != "", false)]) && length(distinct([for k in keys(var.tags) : lower(k)])) == length(var.tags)
    error_message = "Supply all four GR-003 values without blanks or duplicate keys differing only by case."
  }
}
