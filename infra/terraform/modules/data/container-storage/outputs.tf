output "extension_type" {
  description = "Publisher extension identifier."
  value       = azurerm_kubernetes_cluster_extension.this.extension_type
}

output "cluster_id" {
  description = "Target managed cluster resource ID."
  value       = azurerm_kubernetes_cluster_extension.this.cluster_id
}

output "upgrade_rehearsal_ref" {
  description = "Caller reference for the approved test-cluster exercise."
  value       = var.upgrade_rehearsal_ref
}

output "workload_class" {
  description = "Caller-declared workload class for the cluster admission review."
  value       = var.workload_class
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_kubernetes_cluster_extension.this.id
}
