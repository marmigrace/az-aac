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
