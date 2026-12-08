variable "name" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9-]{4,48}[a-zA-Z0-9]$", var.name))
    error_message = "Namespace name must be 6-50 letters, numbers or hyphens, starting with a letter and not ending with a hyphen."
  }
}

variable "resource_group_name" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.resource_group_name)) > 0
    error_message = "Provide an existing resource group name."
  }
}

variable "location" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && var.location == trimspace(var.location)
    error_message = "Provide a region without surrounding whitespace."
  }
}

variable "tags" {
  type     = map(string)
  nullable = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 requires nonblank cost_centre, owner, environment and data_classification tags."
  }
}

variable "sku" {
  description = "Standard or Premium."
  type        = string
  nullable    = false
  validation {
    condition     = contains(["Standard", "Premium"], var.sku)
    error_message = "Use Standard or Premium; Basic has no private endpoints and Dedicated is not designed."
  }
}

variable "capacity" {
  description = "Throughput units (Standard: 1 to 40) or processing units (Premium: 1, 2, 4, 6, 8, 10, 12 or 16)."
  type        = number
  nullable    = false
  validation {
    condition = var.sku == "Premium" ? contains([1, 2, 4, 6, 8, 10, 12, 16], var.capacity) : (
      var.capacity == floor(var.capacity) && var.capacity >= 1 && var.capacity <= 40
    )
    error_message = "Use a whole number from 1 to 40 for Standard, or 1, 2, 4, 6, 8, 10, 12 or 16 for Premium."
  }
}

variable "event_hubs" {
  description = "Event hubs by name. List only consumer groups other than $Default."
  type = map(object({
    partition_count        = number
    message_retention_days = number
    consumer_groups        = optional(set(string), [])
  }))
  nullable = false
  validation {
    condition     = length(var.event_hubs) > 0
    error_message = "Provide at least one event hub."
  }
  validation {
    condition     = alltrue([for name in keys(var.event_hubs) : can(regex("^[a-zA-Z0-9]([a-zA-Z0-9._-]{0,254}[a-zA-Z0-9])?$", name))])
    error_message = "Event hub names are 1-256 letters, numbers, periods, hyphens or underscores, starting and ending with a letter or number."
  }
  validation {
    condition = alltrue(flatten([
      for hub in values(var.event_hubs) : [
        for group in hub.consumer_groups : can(regex("^[a-zA-Z0-9]([a-zA-Z0-9._-]{0,48}[a-zA-Z0-9])?$", group))
      ]
    ]))
    error_message = "Consumer group names are 1-50 letters, numbers, periods, hyphens or underscores, starting and ending with a letter or number."
  }
  validation {
    condition = alltrue([
      for hub in values(var.event_hubs) :
      hub.partition_count == floor(hub.partition_count) && hub.partition_count >= 1 && hub.partition_count <= (var.sku == "Premium" ? 100 : 32)
    ])
    error_message = "partition_count must be a whole number: 1 to 32 for Standard, 1 to 100 for Premium."
  }
  validation {
    condition = alltrue([
      for hub in values(var.event_hubs) :
      hub.message_retention_days == floor(hub.message_retention_days) && hub.message_retention_days >= 1 && hub.message_retention_days <= (var.sku == "Premium" ? 90 : 7)
    ])
    error_message = "message_retention_days must be a whole number: 1 to 7 for Standard, 1 to 90 for Premium."
  }
}

variable "private_endpoint_subnet_id" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("/virtualNetworks/[^/]+/subnets/[^/ ]+$", var.private_endpoint_subnet_id))
    error_message = "Provide the resource ID of a subnet."
  }
}

variable "private_dns_zone_id" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("/privateDnsZones/[^/ ]+$", var.private_dns_zone_id))
    error_message = "Provide the resource ID of a private DNS zone."
  }
}

variable "maximum_throughput_units" {
  description = "Turns on auto-inflate (Standard only) up to this number. Null leaves it off. Raise capacity to match any growth before the next apply."
  type        = number
  default     = null
  validation {
    condition = var.maximum_throughput_units == null ? true : (
      var.sku == "Standard" &&
      var.maximum_throughput_units == floor(var.maximum_throughput_units) &&
      var.maximum_throughput_units >= var.capacity &&
      var.maximum_throughput_units <= 20
    )
    error_message = "Auto-inflate needs Standard and a whole number from capacity to 20, the Microsoft module's limit."
  }
}

variable "trusted_service_access_enabled" {
  description = "Let trusted Microsoft services bypass the network rules. Enable only with an approved exception."
  type        = bool
  default     = false
  nullable    = false
}

variable "lock" {
  description = "EH-STD-009: a CanNotDelete lock on the namespace. Omit it to get the lock. Set it to null only with an approved exception."
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = {
    kind = "CanNotDelete"
  }
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "EH-STD-009: only CanNotDelete is supported. Set lock = null only with an approved exception."
  }
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}
