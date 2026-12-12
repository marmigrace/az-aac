variable "location" {
  description = "Approved Azure region code."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9]+$", var.location))
    error_message = "Check the documented format for location."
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

variable "partitions" {
  description = "Number of partitions for the S1 service."
  type        = number
  nullable    = false
  validation {
    condition     = contains([1, 2, 3], var.partitions)
    error_message = "This candidate permits 1, 2 or 3 only. Confirm quota and cost before provisioning."
  }
}

variable "replicas" {
  description = "Number of replicas for the S1 service."
  type        = number
  nullable    = false
  validation {
    condition     = contains([1, 2, 3], var.replicas)
    error_message = "This candidate permits 1, 2 or 3 only. Confirm quota and cost before provisioning."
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
