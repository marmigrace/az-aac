output "id" {
  value = module.virtual_network.resource_id
}

output "name" {
  value = module.virtual_network.name
}

output "parent_id" {
  value = module.virtual_network.resource.parent_id
}

output "location" {
  value = module.virtual_network.resource.location
}

output "address_space" {
  value = var.address_space
}

output "subnet_ids" {
  description = "Subnet resource IDs, keyed as in var.subnets."
  value       = { for key, subnet in module.virtual_network.subnets : key => subnet.resource_id }
}

output "subnet_settings" {
  description = "Configured subnet security and routing attributes from the AVM resource bodies. Effective Azure behaviour still needs verification."
  value = {
    for key, subnet in module.virtual_network.subnets : key => {
      network_security_group_id         = try(subnet.resource.body.properties.networkSecurityGroup.id, null)
      route_table_id                    = try(subnet.resource.body.properties.routeTable.id, null)
      private_endpoint_network_policies = subnet.resource.body.properties.privateEndpointNetworkPolicies
      default_outbound_access_enabled   = subnet.resource.body.properties.defaultOutboundAccess
    }
  }
}
