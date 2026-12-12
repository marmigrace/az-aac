output "gateway_url" {
  description = "Gateway URL for private DNS and TLS checks."
  value       = azurerm_api_management.this.gateway_url
}

output "name" {
  description = "Service name used for API policy attachment."
  value       = azurerm_api_management.this.name
}

output "network_type" {
  description = "Gateway network mode."
  value       = azurerm_api_management.this.virtual_network_type
}

output "principal_id" {
  description = "System identity object ID for backend permissions."
  value       = azurerm_api_management.this.identity[0].principal_id
}

output "private_ip_addresses" {
  description = "Service private addresses for the network owner."
  value       = azurerm_api_management.this.private_ip_addresses
}

output "resource_group_name" {
  description = "Group containing the gateway."
  value       = azurerm_api_management.this.resource_group_name
}

output "service_id" {
  description = "Existing gateway resource ID for authorised consumers."
  value       = azurerm_api_management.this.id
}

output "sku_name" {
  description = "Planned test tier and capacity."
  value       = azurerm_api_management.this.sku_name
}
