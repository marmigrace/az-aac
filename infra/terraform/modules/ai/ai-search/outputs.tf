output "search_units" {
  description = "Dedicated units to price before deployment."
  value       = azurerm_search_service.this.replica_count * azurerm_search_service.this.partition_count
}

output "service_id" {
  description = "Private endpoint target and service scope."
  value       = azurerm_search_service.this.id
}

output "service_name" {
  description = "Service name for private DNS checks."
  value       = azurerm_search_service.this.name
}
