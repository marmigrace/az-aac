output "policy_id" {
  description = "Dedicated Enhanced VM backup policy ID."
  value       = azurerm_backup_policy_vm.daily.id
}

output "protected_item_id" {
  description = "Protected item to query for job status and recovery points."
  value       = azurerm_backup_protected_vm.source.id
}

output "schedule" {
  description = "Requested settings for comparison with the effective policy and actual recovery points."
  value = {
    source_vm_id    = azurerm_backup_protected_vm.source.source_vm_id
    vault_id        = data.azurerm_recovery_services_vault.existing.id
    backup_time_utc = azurerm_backup_policy_vm.daily.backup[0].time
    retention_days  = azurerm_backup_policy_vm.daily.retention_daily[0].count
  }
}
