output "private_endpoint_id" {
  description = "Endpoint for the approved network path."
  value       = azurerm_private_endpoint.service.id
}

output "clustering" {
  description = "Cluster protocol required by clients."
  value       = azurerm_managed_redis.this.default_database[0].clustering_policy
}

output "sku" {
  description = "Cache service size."
  value       = azurerm_managed_redis.this.sku_name
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_managed_redis.this.id
}
