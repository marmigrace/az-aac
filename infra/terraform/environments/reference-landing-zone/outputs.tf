output "hub_id" {
  description = "Hub VNet resource ID."
  value       = module.hub.id
}

output "hub_subnet_ids" {
  description = "Hub subnet resource IDs, keyed as in var.hub.subnets."
  value       = module.hub.subnet_ids
}

output "spoke_ids" {
  description = "Spoke VNet resource IDs, keyed as in var.spokes."
  value       = { for k, m in module.spoke : k => m.id }
}

output "spoke_subnet_ids" {
  description = "Spoke subnet resource IDs, keyed by spoke then subnet."
  value       = { for k, m in module.spoke : k => m.subnet_ids }
}

output "hub_to_spoke_peering_ids" {
  description = "Peering resource IDs on the hub side, keyed as in var.spokes."
  value       = { for k, p in azurerm_virtual_network_peering.hub_to_spoke : k => p.id }
}

output "spoke_to_hub_peering_ids" {
  description = "Peering resource IDs on the spoke side, keyed as in var.spokes."
  value       = { for k, p in azurerm_virtual_network_peering.spoke_to_hub : k => p.id }
}

output "inspection_firewall_ids" {
  description = "Candidate inspection firewall IDs. The current forwarded-traffic plan policy remains a deployment gate."
  value       = module.inspection_firewall[*].id
}

output "inspection_route_table_ids" {
  description = "Paired inspection table IDs, empty when inspection is disabled."
  value       = var.inspection == null ? {} : module.inspection_routes[0].route_table_ids
}

output "inspection_nsg_ids" {
  description = "NSGs owned by the two selected workload subnets."
  value       = { for side, group in module.inspection_nsg : side => group.id }
}

output "private_registry_endpoint_ids" {
  description = "Endpoint request IDs. A request does not establish approval or working name resolution."
  value       = { for key, endpoint in module.private_registry_endpoint : key => endpoint.id }
}

output "private_registry_dns_zone_id" {
  description = "Selected registry zone ID, null when the path is disabled."
  value       = local.registry_zone_id
}

output "spoke_subnet_settings" {
  description = "Subnet security and route bindings read from the configured AVM resources."
  value       = { for key, spoke in module.spoke : key => spoke.subnet_settings }
}
