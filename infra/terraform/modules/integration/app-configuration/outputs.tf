output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_app_configuration.this.id
}

output "name" {
  description = "Resolved service name."
  value       = azurerm_app_configuration.this.name
}

output "soft_delete_retention_days" {
  description = "Recovery window selected at creation."
  value       = azurerm_app_configuration.this.soft_delete_retention_days
}
