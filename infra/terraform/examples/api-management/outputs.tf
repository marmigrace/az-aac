output "gateway_url" {
  description = "Gateway URL for private DNS and TLS checks."
  value       = module.service.gateway_url
}

output "name" {
  description = "Service name used for API policy attachment."
  value       = module.service.name
}

output "network_type" {
  description = "Gateway network mode."
  value       = module.service.network_type
}

output "principal_id" {
  description = "System identity object ID for backend permissions."
  value       = module.service.principal_id
}

output "private_ip_addresses" {
  description = "Service private addresses for the network owner."
  value       = module.service.private_ip_addresses
}

output "resource_group_name" {
  description = "Group containing the gateway."
  value       = module.service.resource_group_name
}

output "service_id" {
  description = "Existing gateway resource ID for authorised consumers."
  value       = module.service.service_id
}

output "sku_name" {
  description = "Planned test tier and capacity."
  value       = module.service.sku_name
}
