locals {
  inspection_sides = var.inspection == null ? {} : {
    source      = var.inspection.source_workload
    destination = var.inspection.destination_workload
  }
  inspection_spoke_keys = [for workload in local.inspection_sides : workload.spoke_key]
  inspection_subnets = {
    for side, workload in local.inspection_sides : side => var.spokes[workload.spoke_key].subnets[workload.subnet_key]
  }
  inspection_bindings = {
    for side, workload in local.inspection_sides : jsonencode([workload.spoke_key, workload.subnet_key]) => {
      network_security_group_id = module.inspection_nsg[side].id
      route_table_id            = module.inspection_routes[0].route_table_ids[side]
    }
  }
  inspected_spokes = {
    for key, spoke in var.spokes : key => merge(spoke, {
      subnets = {
        for subnet_key, subnet in spoke.subnets : subnet_key => merge(
          subnet, try(local.inspection_bindings[jsonencode([key, subnet_key])], {})
        )
      }
    })
  }
}

data "azurerm_public_ip" "inspection" {
  count = var.inspection == null ? 0 : 1

  name                = try(split("/", var.inspection.public_ip_address_id)[8], "invalid")
  resource_group_name = try(split("/", var.inspection.public_ip_address_id)[4], "invalid")

  lifecycle {
    postcondition {
      condition = (
        lower(self.id) == lower(var.inspection.public_ip_address_id) &&
        lower(self.location) == lower(var.location) && self.sku == "Standard" && self.allocation_method == "Static"
      )
      error_message = "Inspection requires the exact Standard static public IP in this subscription and region."
    }
  }
}

module "inspection_policy" {
  count = var.inspection == null ? 0 : 1

  source              = "../../modules/networking/firewall-policy"
  name                = var.inspection.policy_name
  resource_group_name = var.inspection.resource_group_name
  location            = var.location
  network_rules       = var.inspection.flows
  tags                = var.tags
}

module "inspection_firewall" {
  count = var.inspection == null ? 0 : 1

  source               = "../../modules/networking/azure-firewall"
  name                 = var.inspection.firewall_name
  resource_group_name  = var.inspection.resource_group_name
  location             = var.location
  subnet_id            = module.hub.subnet_ids[var.inspection.firewall_subnet_key]
  public_ip_address_id = data.azurerm_public_ip.inspection[0].id
  firewall_policy_id   = module.inspection_policy[0].id
  tags                 = var.tags
}

module "inspection_routes" {
  count = var.inspection == null ? 0 : 1

  source              = "../../modules/networking/route-table"
  location            = var.location
  next_hop_ip_address = module.inspection_firewall[0].private_ip_address
  tags                = var.tags
  spokes = {
    for side, workload in local.inspection_sides : side => {
      name                = workload.route_table_name
      resource_group_name = var.spokes[workload.spoke_key].resource_group_name
      subnet_cidr         = one(local.inspection_subnets[side].address_prefixes)
    }
  }
}

module "inspection_nsg" {
  for_each = local.inspection_sides

  source              = "../../modules/networking/network-security-group"
  name                = each.value.nsg_name
  resource_group_name = var.spokes[each.value.spoke_key].resource_group_name
  location            = var.location
  subnet_cidr         = one(local.inspection_subnets[each.key].address_prefixes)
  peer_cidrs          = concat(var.hub.address_space, flatten([for key, spoke in var.spokes : spoke.address_space if key != each.value.spoke_key]))
  tags                = var.tags
  rules = [for index, key in sort(keys(var.inspection.flows)) : {
    name             = key
    flow_id          = key
    priority         = 100 + index
    direction        = each.key == "source" ? "Outbound" : "Inbound"
    protocol         = var.inspection.flows[key].protocol == "TCP" ? "Tcp" : "Udp"
    local_cidr       = each.key == "source" ? var.inspection.flows[key].source_cidr : var.inspection.flows[key].destination_cidr
    peer_cidr        = each.key == "source" ? var.inspection.flows[key].destination_cidr : var.inspection.flows[key].source_cidr
    destination_port = var.inspection.flows[key].destination_port
  }]
}
