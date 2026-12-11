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
  description = "SB-STD-007: the region. The adopter must pick one with availability zones. The module cannot check this."
  type        = string
  nullable    = false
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

variable "capacity" {
  description = "Messaging units. The module always uses the Premium tier (SB-STD-001)."
  type        = number
  nullable    = false
  validation {
    condition     = contains([1, 2, 4, 8, 16], var.capacity)
    error_message = "Premium sells 1, 2, 4, 8 or 16 messaging units."
  }
}

variable "queues" {
  description = "Queues by name. Auto-delete on idle is not offered and stays off (SB-STD-012). role_assignments take only the Data Sender and Data Receiver roles (SB-STD-005)."
  type = map(object({
    max_delivery_count                   = optional(number, 10)
    dead_lettering_on_message_expiration = optional(bool, false)
    default_message_ttl                  = optional(string)
    role_assignments = optional(map(object({
      principal_id = string
      role         = string
    })), {})
  }))
  default  = {}
  nullable = false
  validation {
    condition = alltrue(flatten([
      for queue in values(var.queues) : [
        for assignment in values(queue.role_assignments) :
        contains(["Azure Service Bus Data Sender", "Azure Service Bus Data Receiver"], assignment.role)
      ]
    ]))
    error_message = "SB-STD-005: assign only Azure Service Bus Data Sender or Azure Service Bus Data Receiver. Data Owner needs an approved exception and is not offered."
  }
  validation {
    condition     = alltrue([for name in keys(var.queues) : can(regex("^[a-zA-Z0-9]([a-zA-Z0-9._/-]{0,258}[a-zA-Z0-9])?$", name))])
    error_message = "Queue names are 1-260 letters, numbers, periods, hyphens, underscores or slashes, starting and ending with a letter or number."
  }
}

variable "topics" {
  description = "Topics by name, with their subscriptions. Auto-delete on idle is not offered and stays off (SB-STD-012). role_assignments take only the Data Sender and Data Receiver roles (SB-STD-005)."
  type = map(object({
    default_message_ttl = optional(string)
    subscriptions = optional(map(object({
      max_delivery_count                   = optional(number, 10)
      dead_lettering_on_message_expiration = optional(bool, false)
      default_message_ttl                  = optional(string)
    })), {})
    role_assignments = optional(map(object({
      principal_id = string
      role         = string
    })), {})
  }))
  default  = {}
  nullable = false
  validation {
    condition = alltrue(flatten([
      for topic in values(var.topics) : [
        for assignment in values(topic.role_assignments) :
        contains(["Azure Service Bus Data Sender", "Azure Service Bus Data Receiver"], assignment.role)
      ]
    ]))
    error_message = "SB-STD-005: assign only Azure Service Bus Data Sender or Azure Service Bus Data Receiver. Data Owner needs an approved exception and is not offered."
  }
  validation {
    condition     = alltrue([for name in keys(var.topics) : can(regex("^[a-zA-Z0-9]([a-zA-Z0-9._/-]{0,258}[a-zA-Z0-9])?$", name))])
    error_message = "Topic names are 1-260 letters, numbers, periods, hyphens, underscores or slashes, starting and ending with a letter or number."
  }
}

variable "role_assignments" {
  description = "SB-STD-005: roles at namespace scope. Use queue or topic role_assignments for a narrower scope. Subscription scope is not offered."
  type = map(object({
    principal_id = string
    role         = string
  }))
  default  = {}
  nullable = false
  validation {
    condition = alltrue([
      for assignment in values(var.role_assignments) :
      contains(["Azure Service Bus Data Sender", "Azure Service Bus Data Receiver"], assignment.role)
    ])
    error_message = "SB-STD-005: assign only Azure Service Bus Data Sender or Azure Service Bus Data Receiver. Data Owner needs an approved exception and is not offered."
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

variable "diagnostic_workspace_id" {
  description = "SB-STD-008: the Log Analytics workspace that receives OperationalLogs and RuntimeAuditLogs."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("/workspaces/[^/ ]+$", var.diagnostic_workspace_id))
    error_message = "Provide the resource ID of a Log Analytics workspace."
  }
}

variable "action_group_id" {
  description = "SB-STD-009: the action group that every alert notifies."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("/actionGroups/[^/ ]+$", var.action_group_id))
    error_message = "Provide the resource ID of an action group."
  }
}

variable "alert_thresholds" {
  description = "SB-STD-009: thresholds the adopter chooses. Counts and bytes are maximums over 15 minutes, errors and throttled requests are totals, CPU and memory are percentages."
  type = object({
    active_messages        = number
    dead_lettered_messages = number
    size_bytes             = number
    server_errors          = number
    throttled_requests     = number
    cpu_percent            = number
    memory_percent         = number
  })
  nullable = false
  validation {
    condition     = alltrue([for value in values(var.alert_thresholds) : value >= 0])
    error_message = "Thresholds cannot be negative."
  }
  validation {
    condition     = var.alert_thresholds.cpu_percent <= 100 && var.alert_thresholds.memory_percent <= 100
    error_message = "CPU and memory thresholds are percentages, 0 to 100."
  }
}

variable "trusted_service_access_enabled" {
  description = "Let trusted Microsoft services bypass the network rules. Enable only with an approved exception."
  type        = bool
  default     = false
  nullable    = false
}

variable "lock" {
  description = "SB-STD-010: a CanNotDelete lock on the namespace. Omit it to get the lock. Set it to null only with an approved exception."
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = {
    kind = "CanNotDelete"
  }
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "SB-STD-010: only CanNotDelete is supported. Set lock = null only with an approved exception."
  }
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}
