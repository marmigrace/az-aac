output "account_id" {
  description = "Account ID for the private endpoint owner."
  value       = module.this.account_id
}

output "deployment_id" {
  description = "Deployment resource ID or null."
  value       = module.this.deployment_id
}

output "project_id" {
  description = "Scope for reviewed project grants."
  value       = module.this.project_id
}

output "project_name" {
  description = "Project for the consumer handover."
  value       = module.this.project_name
}
