output "size_gib" {
  description = "Provisioned empty disk capacity in GiB."
  value       = azurerm_managed_disk.this.disk_size_gb
}

output "media" {
  description = "Selected storage and redundancy."
  value       = azurerm_managed_disk.this.storage_account_type
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_managed_disk.this.id
}
