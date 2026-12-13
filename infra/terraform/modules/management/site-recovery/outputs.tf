output "protection_container_ids" {
  description = "Source and target containers within the single regional fabric."
  value = {
    source = azurerm_site_recovery_protection_container.source.id
    target = azurerm_site_recovery_protection_container.target.id
  }
}

output "protection_container_mapping_id" {
  description = "Mapping with automatic Mobility service updates."
  value       = azurerm_site_recovery_protection_container_mapping.this.id
}

output "replicated_vm_id" {
  description = "Protected item ID. Creation does not prove successful recovery."
  value       = azurerm_site_recovery_replicated_vm.this.id
}

output "replication_policy_id" {
  description = "Dedicated replication policy ID."
  value       = azurerm_site_recovery_replication_policy.this.id
}

output "site_recovery_fabric_id" {
  description = "Single regional fabric ID used for zone-to-zone replication."
  value       = azurerm_site_recovery_fabric.this.id
}
