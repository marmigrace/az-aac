output "subnet_id" {
  description = "Selected migration network attachment."
  value       = azurerm_database_migration_service.this.subnet_id
}

output "sku" {
  description = "Provisioned service tier."
  value       = azurerm_database_migration_service.this.sku_name
}

output "rehearsal_ref" {
  description = "Reference to the source and target compatibility rehearsal."
  value       = var.rehearsal_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_database_migration_service.this.id
}
