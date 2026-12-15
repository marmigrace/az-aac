output "fqdn" {
  description = "Generated DNS name for review by the domain owner."
  value       = azurerm_traffic_manager_profile.this.fqdn
}

output "id" {
  description = "Traffic Manager profile resource ID."
  value       = azurerm_traffic_manager_profile.this.id
}

output "priorities" {
  description = "Endpoint priorities by role."
  value       = { for key, endpoint in azurerm_traffic_manager_external_endpoint.this : key => endpoint.priority }
}
