output "extension_type" {
  description = "Publisher extension identifier."
  value       = module.service.extension_type
}

output "cluster_id" {
  description = "Target managed cluster resource ID."
  value       = module.service.cluster_id
}

output "upgrade_rehearsal_ref" {
  description = "Caller reference for the approved test-cluster exercise."
  value       = module.service.upgrade_rehearsal_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}

output "nvme_pool_id" {
  description = "Optional AKS node pool ID."
  value       = module.service.nvme_pool_id
}

output "cluster_manifests" {
  description = "Storage class and pod YAML for the cluster owner."
  value       = module.service.cluster_manifests
}
