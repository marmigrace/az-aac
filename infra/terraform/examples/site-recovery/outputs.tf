output "replicated_vm_id" {
  description = "Protected item ID. Recovery is not yet exercised."
  value       = module.site_recovery.replicated_vm_id
}
