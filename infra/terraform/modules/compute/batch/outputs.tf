output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_batch_account.this.id
}

output "name" {
  description = "Resolved service name."
  value       = azurerm_batch_account.this.name
}

output "pool_allocation_mode" {
  description = "Pool allocation mode for capacity planning."
  value       = azurerm_batch_account.this.pool_allocation_mode
}
