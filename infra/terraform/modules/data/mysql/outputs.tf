output "retention_days" {
  description = "Selected recovery window in days."
  value       = azurerm_mysql_flexible_server.this.backup_retention_days
}

output "engine" {
  description = "MySQL engine version."
  value       = azurerm_mysql_flexible_server.this.version
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_mysql_flexible_server.this.id
}
