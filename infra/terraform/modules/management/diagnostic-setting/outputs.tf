output "id" {
  description = "ID of the diagnostic setting, or null when disabled."
  value       = one(azurerm_monitor_diagnostic_setting.this[*].id)
}

output "name" {
  description = "Name of the diagnostic setting."
  value       = var.name
}

output "diagnostic_setting_id" {
  description = "Same as id. Null when the module manages no setting."
  value       = one(azurerm_monitor_diagnostic_setting.this[*].id)
}
