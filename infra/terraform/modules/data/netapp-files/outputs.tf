output "pool_id" {
  description = "Capacity pool resource ID for a separate volume design."
  value       = azurerm_netapp_pool.capacity.id
}

output "pool_size_tib" {
  description = "Provisioned capacity in TiB."
  value       = azurerm_netapp_pool.capacity.size_in_tb
}

output "service_level" {
  description = "Pool performance tier."
  value       = azurerm_netapp_pool.capacity.service_level
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_netapp_account.this.id
}

output "volume_quotas_gib" {
  description = "Configured protected volume quotas by volume name."
  value       = { for name, volume in azurerm_netapp_volume.protected : name => volume.storage_quota_in_gb }
}

output "volume_ids" {
  description = "Volume IDs for the monitoring and recovery inventory."
  value       = { for name, volume in azurerm_netapp_volume.protected : name => volume.id }
}
