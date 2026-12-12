output "id" {
  description = "Zone ID for the service module's private_dns_zone_id input."
  value       = azurerm_private_dns_zone.this.id
}

output "name" {
  description = "Private DNS zone name."
  value       = azurerm_private_dns_zone.this.name
}

output "virtual_network_link_ids" {
  description = "Resolution link IDs keyed by the caller's link names."
  value       = { for name, link in azurerm_private_dns_zone_virtual_network_link.this : name => link.id }
}
