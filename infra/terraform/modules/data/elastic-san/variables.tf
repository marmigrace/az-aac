variable "name" {
  type        = string
  nullable    = false
  description = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,23}$", var.name))
    error_message = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
  }
}

variable "resource_group_name" {
  type        = string
  nullable    = false
  description = "Use the existing endpoint resource group."
  validation {
    condition     = can(regex("^[A-Za-z0-9_-]{1,90}$", var.resource_group_name))
    error_message = "Use the existing endpoint resource group."
  }
}

variable "location" {
  type        = string
  nullable    = false
  description = "Supply the endpoint subnet region code in lower case."
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,39}$", var.location))
    error_message = "Supply the endpoint subnet region code in lower case."
  }
}

variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Tag the private endpoint with cost_centre, environment, owner and data_classification. Keep tag keys unique regardless of case."
  validation {
    condition     = alltrue([for key in ["cost_centre", "environment", "owner", "data_classification"] : try(trimspace(var.tags[key]) != "", false)]) && length(distinct([for key in keys(var.tags) : lower(key)])) == length(var.tags) && alltrue([for k, v in var.tags : try(trimspace(k) == k && k != "" && trimspace(v) != "", false)])
    error_message = "Tag the private endpoint with cost_centre, environment, owner and data_classification. Keep tag keys unique regardless of case."
  }
}

variable "elastic_san_id" {
  type        = string
  nullable    = false
  description = "Use the existing private Elastic SAN resource ID in this subscription."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]ElasticSan/elasticSans/[a-z0-9_.-]+$", var.elastic_san_id))
    error_message = "Use the existing private Elastic SAN resource ID in this subscription."
  }
}

variable "transport_exception_ref" {
  type        = string
  nullable    = false
  description = "Give a signed GR-002 exception reference of 4 to 64 letters, digits, dots, dashes or underscores."
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9._-]{3,63}$", var.transport_exception_ref))
    error_message = "Give a signed GR-002 exception reference of 4 to 64 letters, digits, dots, dashes or underscores."
  }
}

variable "private_san_review_ref" {
  type        = string
  nullable    = false
  description = "Give a private SAN verification reference of 4 to 64 letters, digits, dots, dashes or underscores."
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9._-]{3,63}$", var.private_san_review_ref))
    error_message = "Give a private SAN verification reference of 4 to 64 letters, digits, dots, dashes or underscores."
  }
}

variable "private_endpoint_subnet_id" {
  type        = string
  nullable    = false
  description = "Supply the private endpoint subnet ID in the deployment subscription."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.private_endpoint_subnet_id))
    error_message = "Supply the private endpoint subnet ID in the deployment subscription."
  }
}

variable "private_dns_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing privatelink.blob.core.windows.net DNS zone ID."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]Network/privateDnsZones/privatelink[.]blob[.]core[.]windows[.]net$", var.private_dns_zone_id))
    error_message = "Supply the existing privatelink.blob.core.windows.net DNS zone ID."
  }
}
