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

output "replication_configuration" {
  description = "Planned placement and policy attributes for change review. Values do not demonstrate measured recovery objectives."
  value = {
    source_vm_id               = azurerm_site_recovery_replicated_vm.this.source_vm_id
    target_resource_group_id   = azurerm_site_recovery_replicated_vm.this.target_resource_group_id
    target_zone                = azurerm_site_recovery_replicated_vm.this.target_zone
    target_network_id          = azurerm_site_recovery_replicated_vm.this.target_network_id
    test_network_id            = azurerm_site_recovery_replicated_vm.this.test_network_id
    retention_minutes          = azurerm_site_recovery_replication_policy.this.recovery_point_retention_in_minutes
    snapshot_frequency_minutes = azurerm_site_recovery_replication_policy.this.application_consistent_snapshot_frequency_in_minutes
    automatic_updates_enabled  = one(azurerm_site_recovery_protection_container_mapping.this.automatic_update).enabled
  }
}
