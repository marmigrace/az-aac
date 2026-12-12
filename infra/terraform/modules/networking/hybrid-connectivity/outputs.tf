output "id" {
  description = "Resource ID to hand to the connection owner."
  value       = azurerm_virtual_network_gateway.this.id
}

output "public_ip_ids" {
  description = "Public IP resource IDs by gateway instance."
  value       = [for config in azurerm_virtual_network_gateway.this.ip_configuration : config.public_ip_address_id]
}
