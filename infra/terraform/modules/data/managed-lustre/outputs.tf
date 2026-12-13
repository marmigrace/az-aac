output "sku" {
  description = "Selected storage throughput profile."
  value       = azurerm_managed_lustre_file_system.this.sku_name
}

output "capacity_tib" {
  description = "Fixed capacity in TiB."
  value       = azurerm_managed_lustre_file_system.this.storage_capacity_in_tb
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_managed_lustre_file_system.this.id
}
