variable "subscription_id" {
  type     = string
  nullable = false
}

variable "name" {
  type     = string
  nullable = false
}

variable "resource_group_name" {
  type     = string
  nullable = false
}

variable "location" {
  type     = string
  nullable = false
}

variable "tags" {
  type     = map(string)
  nullable = false
}

variable "sku" {
  description = "Standard or Premium."
  type        = string
  nullable    = false
}

variable "capacity" {
  description = "Throughput units (Standard) or processing units (Premium)."
  type        = number
  nullable    = false
}

variable "event_hubs" {
  description = "Event hubs by name. List only consumer groups other than $Default."
  type = map(object({
    partition_count        = number
    message_retention_days = number
    consumer_groups        = optional(set(string), [])
  }))
  nullable = false
}

variable "private_endpoint_subnet_id" {
  type     = string
  nullable = false
}

variable "private_dns_zone_id" {
  type     = string
  nullable = false
}

# Optional. Defaults match the module, which also validates the values.

variable "maximum_throughput_units" {
  description = "Turns on auto-inflate (Standard only). Raise capacity to match any growth before the next apply."
  type        = number
  default     = null
}

variable "trusted_service_access_enabled" {
  description = "Enable only with an approved exception."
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
}

variable "enable_telemetry" {
  type     = bool
  default  = false
  nullable = false
}
