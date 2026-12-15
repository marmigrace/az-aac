output "replicated_vm_id" {
  description = "Protected item ID. Recovery is not yet exercised."
  value       = module.site_recovery.replicated_vm_id
}

output "replication_configuration" {
  description = "Planned placement and policy for review before apply."
  value       = module.site_recovery.replication_configuration
}
