output "api_name" {
  description = "Bound API for the operator to verify."
  value       = azurerm_api_management_api_policy.this.api_name
}

output "policy_id" {
  description = "Child policy ID."
  value       = azurerm_api_management_api_policy.this.id
}

output "policy_sha256" {
  description = "Digest of the provider policy text. Compare semantic XML after read-back."
  value       = sha256(azurerm_api_management_api_policy.this.xml_content)
}
