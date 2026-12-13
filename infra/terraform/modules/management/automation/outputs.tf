output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_automation_account.this.id
}

output "name" {
  description = "Resolved service name."
  value       = azurerm_automation_account.this.name
}

output "sku_name" {
  description = "Account pricing tier."
  value       = azurerm_automation_account.this.sku_name
}
