variable "name" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9_.-]{0,62}[A-Za-z0-9_]$", var.name))
    error_message = "VNet name must be 2–64 characters, start with an alphanumeric and end with an alphanumeric or underscore; only alphanumerics, underscores, periods and hyphens are allowed."
  }
}

variable "parent_id" {
  description = "Resource ID of an existing resource group."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^/subscriptions/[^/]+/resourceGroups/[^/]*[^/ .]$", var.parent_id))
    error_message = "Provide the resource ID of an existing resource group."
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

variable "address_space" {
  type     = list(string)
  nullable = false
  validation {
    condition = length(var.address_space) > 0 && alltrue([
      for prefix in var.address_space : try(
        can(cidrnetmask(prefix)) &&
        prefix == "${cidrhost(prefix, 0)}/${tonumber(split("/", prefix)[1])}",
        false
      )
    ])
    error_message = "Provide at least one canonical IPv4 CIDR prefix, without host bits."
  }
  validation {
    condition = try(alltrue(flatten([
      for i, a in var.address_space : [
        for j, b in var.address_space : i == j || (
          cidrsubnet("${cidrhost(a, 0)}/${min(tonumber(split("/", a)[1]), tonumber(split("/", b)[1]))}", 0, 0) !=
          cidrsubnet("${cidrhost(b, 0)}/${min(tonumber(split("/", a)[1]), tonumber(split("/", b)[1]))}", 0, 0)
        )
      ]
    ])), false)
    error_message = "Address prefixes must be valid and must not overlap or repeat."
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

variable "subnets" {
  description = "Subnets keyed by a stable name. Default outbound access is off."
  type = map(object({
    name                            = string
    address_prefixes                = list(string)
    network_security_group_id       = optional(string)
    route_table_id                  = optional(string)
    nat_gateway_id                  = optional(string)
    delegation                      = optional(string)
    default_outbound_access_enabled = optional(bool, false)
  }))
  default  = {}
  nullable = false

  validation {
    condition     = length(distinct([for s in var.subnets : lower(s.name)])) == length(var.subnets)
    error_message = "Subnet names must be unique."
  }
  validation {
    condition = alltrue([for s in var.subnets : length(s.address_prefixes) > 0 && alltrue([
      for p in s.address_prefixes : try(
        can(cidrnetmask(p)) && p == "${cidrhost(p, 0)}/${tonumber(split("/", p)[1])}",
        false
      )
    ])])
    error_message = "Each subnet needs at least one canonical IPv4 CIDR prefix."
  }
  validation {
    # Reserved subnets cannot take an NSG. Keep this list aligned with the
    # GR-001 controls; see infra/policy-as-code/VNet.md.
    condition = alltrue([for s in var.subnets :
      contains(["GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet"], s.name)
      ? s.network_security_group_id == null
      : try(can(regex("/providers/Microsoft.Network/networkSecurityGroups/[^/ ]+$", s.network_security_group_id)), false)
    ])
    error_message = "GR-001: every subnet needs a network security group ID, except Azure reserved subnets, which must not have one."
  }
}

variable "diagnostic_settings" {
  description = "Passed to the Azure Verified Module. Empty means none."
  type = map(object({
    name                        = optional(string)
    log_categories              = optional(set(string), [])
    log_groups                  = optional(set(string), ["allLogs"])
    metric_categories           = optional(set(string), ["AllMetrics"])
    workspace_resource_id       = optional(string)
    storage_account_resource_id = optional(string)
  }))
  default  = {}
  nullable = false
  validation {
    condition     = alltrue([for s in values(var.diagnostic_settings) : length(s.log_categories) == 0 || length(s.log_groups) == 0])
    error_message = "Use log_categories or log_groups, not both. To use log_categories, set log_groups = []."
  }
}

variable "lock" {
  description = "Optional delete lock."
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = null
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "Only CanNotDelete is supported; ReadOnly blocks routine updates."
  }
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}

variable "encryption_enforcement" {
  description = "Virtual network encryption mode, or null for none. DropUnencrypted needs a registered subscription feature."
  type        = string
  default     = null
  validation {
    condition     = var.encryption_enforcement == null ? true : contains(["AllowUnencrypted", "DropUnencrypted"], var.encryption_enforcement)
    error_message = "Use AllowUnencrypted, DropUnencrypted or null."
  }
}

variable "ddos_protection_plan_id" {
  description = "Resource ID of an existing DDoS protection plan, or null for none."
  type        = string
  default     = null
  validation {
    condition     = var.ddos_protection_plan_id == null ? true : can(regex("/providers/Microsoft.Network/ddosProtectionPlans/[^/ ]+$", var.ddos_protection_plan_id))
    error_message = "Provide the resource ID of a DDoS protection plan, or null."
  }
}
