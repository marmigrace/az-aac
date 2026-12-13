output "hierarchical_namespace" {
  description = "Namespace selection on the new account."
  value       = azurerm_storage_account.this.is_hns_enabled
}

output "private_endpoint_ids" {
  description = "Private endpoint identifiers indexed by Blob and DFS subresources."
  value       = { for k, v in azurerm_private_endpoint.service : k => v.id }
}

output "recovery_decision_ref" {
  description = "Reference to the external versioning decision."
  value       = var.recovery_decision_ref
}

output "recovery_test_ref" {
  description = "Reference to the independent recovery test."
  value       = var.recovery_test_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_storage_account.this.id
}
