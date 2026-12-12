output "private_endpoint_id" {
  description = "File private endpoint ID."
  value       = azurerm_private_endpoint.file.id
}

output "protocol" {
  description = "Planned share protocol."
  value       = azurerm_storage_share.this.enabled_protocol
}

output "quota_gib" {
  description = "Planned share quota in GiB."
  value       = azurerm_storage_share.this.quota
}

output "share_id" {
  description = "File share resource ID."
  value       = azurerm_storage_share.this.id
}

output "storage_account_id" {
  description = "Dedicated file account ID."
  value       = azurerm_storage_account.this.id
}

output "unc_path" {
  description = "Client mount path with the normal file service hostname."
  value       = "\\\\${azurerm_storage_account.this.name}.file.core.windows.net\\${azurerm_storage_share.this.name}"
}
