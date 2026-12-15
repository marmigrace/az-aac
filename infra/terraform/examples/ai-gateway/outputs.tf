output "api_name" {
  description = "Bound API for the operator to verify."
  value       = module.this.api_name
}

output "policy_id" {
  description = "Child policy ID."
  value       = module.this.policy_id
}

output "policy_sha256" {
  description = "Digest of the provider policy text. Compare semantic XML after read-back."
  value       = module.this.policy_sha256
}
