output "hierarchical_namespace" {
  description = "Namespace selection on the new account."
  value       = module.service.hierarchical_namespace
}

output "private_endpoint_ids" {
  description = "Private endpoint identifiers indexed by Blob and DFS subresources."
  value       = module.service.private_endpoint_ids
}

output "recovery_decision_ref" {
  description = "Reference to the external versioning decision."
  value       = module.service.recovery_decision_ref
}

output "recovery_test_ref" {
  description = "Reference to the independent recovery test."
  value       = module.service.recovery_test_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
