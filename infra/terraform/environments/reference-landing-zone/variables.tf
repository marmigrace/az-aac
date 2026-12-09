variable "subscription_id" {
  description = "Subscription ID, supplied at run time. Never commit it."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.subscription_id)) > 0
    error_message = "Supply the subscription ID through a runtime input."
  }
}

variable "location" {
  description = "Region for the hub and every spoke. One hub serves one region (HUB-STD-013, HUB-STD-014). The adopter supplies it."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && var.location == trimspace(var.location)
    error_message = "Provide a region without surrounding whitespace."
  }
}

variable "tags" {
  description = "Tags for every VNet. The VNet module requires cost_centre, owner, environment and data_classification (GR-003)."
  type        = map(string)
  nullable    = false
}

variable "hub" {
  description = "The hub VNet. Its resource group must exist. Subnets use the VNet module's shape; every non-reserved subnet needs a network security group ID (GR-001)."
  type = object({
    name                = string
    resource_group_name = string
    address_space       = list(string)
    subnets = optional(map(object({
      name                      = string
      address_prefixes          = list(string)
      network_security_group_id = optional(string)
      route_table_id            = optional(string)
    })), {})
  })
  nullable = false

  validation {
    condition     = length(var.hub.address_space) > 0
    error_message = "HUB-STD-001: the hub needs at least one address range."
  }
}

variable "spokes" {
  description = "Spoke VNets keyed by a stable name. Each is peered with the hub in both directions. Give at least one."
  type = map(object({
    name                = string
    resource_group_name = string
    address_space       = list(string)
    subnets = optional(map(object({
      name                      = string
      address_prefixes          = list(string)
      network_security_group_id = optional(string)
      route_table_id            = optional(string)
    })), {})
  }))
  nullable = false

  validation {
    condition     = length(var.spokes) > 0
    error_message = "Give at least one spoke."
  }
  validation {
    condition     = alltrue([for s in var.spokes : length(s.address_space) > 0]) && length(var.hub.address_space) > 0
    error_message = "HUB-STD-001: the hub and every spoke need at least one address range."
  }
  validation {
    # Compare every pair of ranges across the hub and all spokes. Two ranges
    # overlap when they share the same network at the shorter prefix length.
    # Ranges within one VNet are checked by the VNet module.
    condition = try(alltrue(flatten([
      for a in concat(
        [for c in var.hub.address_space : { owner = "hub", cidr = c }],
        flatten([for k, s in var.spokes : [for c in s.address_space : { owner = k, cidr = c }]])
        ) : [
        for b in concat(
          [for c in var.hub.address_space : { owner = "hub", cidr = c }],
          flatten([for k, s in var.spokes : [for c in s.address_space : { owner = k, cidr = c }]])
          ) : (
          a.owner == b.owner ? true : (
            cidrsubnet("${cidrhost(a.cidr, 0)}/${min(tonumber(split("/", a.cidr)[1]), tonumber(split("/", b.cidr)[1]))}", 0, 0) !=
            cidrsubnet("${cidrhost(b.cidr, 0)}/${min(tonumber(split("/", a.cidr)[1]), tonumber(split("/", b.cidr)[1]))}", 0, 0)
          )
        )
      ]
    ])), false)
    error_message = "HUB-STD-001: the hub and spoke address ranges must be valid CIDR prefixes and must not overlap each other."
  }
}

variable "peering_allow_forwarded_traffic" {
  description = "Allow forwarded traffic on both directions of every peering (HUB-STD-007). Leave false unless a recorded path needs it."
  type        = bool
  default     = false
  nullable    = false
}

variable "peering_allow_gateway_transit" {
  description = "Let the hub share its gateway with spokes (HUB-STD-008). Sets allow_gateway_transit on the hub-to-spoke peerings. This root creates no gateway."
  type        = bool
  default     = false
  nullable    = false
}

variable "peering_use_remote_gateways" {
  description = "Let spokes use the hub gateway (HUB-STD-008). Sets use_remote_gateways on the spoke-to-hub peerings. Needs a gateway in the hub, which this root does not create."
  type        = bool
  default     = false
  nullable    = false
}
