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
  description = "SB-STD-007: the region. The adopter must pick one with availability zones. The module cannot check this."
  type        = string
  nullable    = false
}

variable "tags" {
  type     = map(string)
  nullable = false
}

variable "capacity" {
  description = "Messaging units. The module always uses the Premium tier (SB-STD-001)."
  type        = number
  nullable    = false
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
}

variable "role_assignments" {
  description = "SB-STD-005: roles at namespace scope. Use queue or topic role_assignments for a narrower scope. Subscription scope is not offered."
  type = map(object({
    principal_id = string
    role         = string
  }))
  default  = {}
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

variable "diagnostic_workspace_id" {
  description = "SB-STD-008: the Log Analytics workspace that receives OperationalLogs and RuntimeAuditLogs."
  type        = string
  nullable    = false
}

variable "action_group_id" {
  description = "SB-STD-009: the action group that every alert notifies."
  type        = string
  nullable    = false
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
}

# Optional. Defaults match the module, which also validates the values.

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
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}
