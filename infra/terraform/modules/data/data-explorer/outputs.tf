output "private_endpoint_id" {
  description = "Endpoint for the approved network path."
  value       = azurerm_private_endpoint.service.id
}

output "node_count" {
  description = "Requested number of cluster nodes."
  value       = azurerm_kusto_cluster.this.sku[0].capacity
}

output "disk_encryption_enabled" {
  description = "Requested cluster cache protection."
  value       = azurerm_kusto_cluster.this.disk_encryption_enabled
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_kusto_cluster.this.id
}
