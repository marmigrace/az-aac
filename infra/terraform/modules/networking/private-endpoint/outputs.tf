output "id" {
  description = "Private endpoint resource ID for the approval and monitoring inventory."
  value       = azurerm_private_endpoint.this.id
}

output "private_dns_zone_group_id" {
  description = "Managed zone group ID for DNS lifecycle checks."
  value       = azurerm_private_endpoint.this.private_dns_zone_group[0].id
}

output "connection" {
  description = "Requested connection for comparison with the approved inventory. This output does not report approval."
  value = {
    name                = azurerm_private_endpoint.this.name
    subnet_id           = azurerm_private_endpoint.this.subnet_id
    target_id           = azurerm_private_endpoint.this.private_service_connection[0].private_connection_resource_id
    subresource         = one(azurerm_private_endpoint.this.private_service_connection[0].subresource_names)
    manual_request      = azurerm_private_endpoint.this.private_service_connection[0].is_manual_connection
    private_dns_zone_id = one(azurerm_private_endpoint.this.private_dns_zone_group[0].private_dns_zone_ids)
  }
}
