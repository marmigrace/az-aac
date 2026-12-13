variable "inspection" {
  type = object({
    firewall_name        = string
    policy_name          = string
    resource_group_name  = string
    public_ip_address_id = string
    firewall_subnet_key  = string
    review_reference     = string
    source_workload = object({
      spoke_key        = string
      subnet_key       = string
      nsg_name         = string
      route_table_name = string
    })
    destination_workload = object({
      spoke_key        = string
      subnet_key       = string
      nsg_name         = string
      route_table_name = string
    })
    flows = map(object({
      source_cidr      = string
      destination_cidr = string
      protocol         = string
      destination_port = number
    }))
  })
  description = "Optional two-spoke inspection candidate. Requires a dedicated hub firewall subnet, existing Standard static public IP and reviewed flow matrix. The current HUB-STD-007 policy still blocks forwarded traffic."
  default     = null

  validation {
    condition = var.inspection == null ? true : try(
      length(trimspace(var.inspection.review_reference)) >= 8 &&
      !var.peering_allow_forwarded_traffic &&
      var.inspection.source_workload.spoke_key != var.inspection.destination_workload.spoke_key &&
      length(var.inspection.flows) > 0 && length(var.inspection.flows) <= 100 &&
      var.hub.subnets[var.inspection.firewall_subnet_key].route_table_id == null &&
      var.hub.subnets[var.inspection.firewall_subnet_key].name == "AzureFirewallSubnet" &&
      length(var.hub.subnets[var.inspection.firewall_subnet_key].address_prefixes) == 1 &&
      tonumber(split("/", one(var.hub.subnets[var.inspection.firewall_subnet_key].address_prefixes))[1]) <= 26 &&
      alltrue([for workload in [var.inspection.source_workload, var.inspection.destination_workload] :
        length(var.spokes[workload.spoke_key].subnets[workload.subnet_key].address_prefixes) == 1 &&
        var.spokes[workload.spoke_key].subnets[workload.subnet_key].network_security_group_id == null &&
        var.spokes[workload.spoke_key].subnets[workload.subnet_key].route_table_id == null
      ]) &&
      lower(var.inspection.source_workload.nsg_name) != lower(var.inspection.destination_workload.nsg_name) &&
      lower(var.inspection.source_workload.route_table_name) != lower(var.inspection.destination_workload.route_table_name) &&
      alltrue([for key, flow in var.inspection.flows :
        can(regex("^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$", key)) &&
        contains(["TCP", "UDP"], flow.protocol) &&
        floor(flow.destination_port) == flow.destination_port && flow.destination_port >= 1 && flow.destination_port <= 65535 &&
        flow.source_cidr == "${cidrhost(flow.source_cidr, 0)}/32" && flow.destination_cidr == "${cidrhost(flow.destination_cidr, 0)}/32" &&
        alltrue([for side, workload in { source = var.inspection.source_workload, destination = var.inspection.destination_workload } :
          cidrhost("${cidrhost(side == "source" ? flow.source_cidr : flow.destination_cidr, 0)}/${split("/", one(var.spokes[workload.spoke_key].subnets[workload.subnet_key].address_prefixes))[1]}", 0) ==
          cidrhost(one(var.spokes[workload.spoke_key].subnets[workload.subnet_key].address_prefixes), 0)
        ])
    ]), false)
    error_message = "Inspection needs a reviewed non-empty matrix, distinct spokes, selected single-prefix subnets without existing NSG/route ownership, a dedicated hub firewall subnet of /26 or larger and scoped forwarding only. Every flow host must belong to its selected subnet."
  }

  validation {
    condition     = var.inspection == null ? true : can(regex("^/subscriptions/${var.subscription_id}/resourceGroups/[^/]+/providers/Microsoft[.]Network/publicIPAddresses/[^/]+$", var.inspection.public_ip_address_id))
    error_message = "The inspection public IP must belong to this subscription."
  }
}

variable "private_registry_connections" {
  type = map(object({
    name                = string
    resource_group_name = string
    network_key         = string
    subnet_key          = string
    registry_id         = string
    client_spoke_keys   = set(string)
    ownership_confirmed = bool
  }))
  description = "Optional manual private endpoint requests for existing Premium registries. Choose hub for an endpoint reachable from directly peered clients, or one spoke for local clients. Selected networks receive DNS links. Target approval, SKU, public access denial and runtime resolution remain external checks."
  default     = {}
  nullable    = false

  validation {
    condition = try(length(var.private_registry_connections) == 0 ? true : (
      var.private_registry_dns != null && var.private_registry_dns.ownership_confirmed &&
      alltrue([for connection in var.private_registry_connections :
        connection.ownership_confirmed &&
        !anytrue([for workload in local.inspection_sides : workload.spoke_key == connection.network_key && workload.subnet_key == connection.subnet_key]) && length(connection.client_spoke_keys) > 0 &&
        !contains(keys(var.spokes), "hub") &&
        contains(keys(connection.network_key == "hub" ? var.hub.subnets : var.spokes[connection.network_key].subnets), connection.subnet_key) &&
        !contains(["GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet"], (connection.network_key == "hub" ? var.hub.subnets : var.spokes[connection.network_key].subnets)[connection.subnet_key].name) &&
        (connection.network_key == "hub" || alltrue([for key in connection.client_spoke_keys : key == connection.network_key])) &&
        alltrue([for key in connection.client_spoke_keys : contains(keys(var.spokes), key)])
      ]) &&
      length(distinct([for connection in var.private_registry_connections : lower(connection.registry_id)])) == length(var.private_registry_connections)
    ), false)
    error_message = "Each registry needs a single owner-confirmed endpoint, a non-reserved existing subnet key, directly reachable client spoke keys and an owner-confirmed DNS design. Use hub for shared endpoints or one spoke for local clients. Duplicate registry writers are rejected."
  }
}

variable "private_registry_dns" {
  type = object({
    resource_group_name = string
    existing_zone_id    = optional(string)
    ownership_confirmed = bool
    link_hub            = optional(bool, false)
  })
  description = "DNS ownership for private registry requests. Null disables this path. Choose an existing privatelink.azurecr.io zone or create one in the supplied existing resource group."
  default     = null

  validation {
    condition = var.private_registry_dns == null ? true : try(
      var.private_registry_dns.ownership_confirmed &&
      length(trimspace(var.private_registry_dns.resource_group_name)) > 0 &&
    (var.private_registry_dns.existing_zone_id == null || var.private_registry_dns.existing_zone_id == "/subscriptions/${var.subscription_id}/resourceGroups/${var.private_registry_dns.resource_group_name}/providers/Microsoft.Network/privateDnsZones/privatelink.azurecr.io"), false)
    error_message = "Confirm DNS ownership and supply its group. An existing zone must be privatelink.azurecr.io in that group and subscription."
  }
}
