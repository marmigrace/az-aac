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
