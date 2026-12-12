output "account_id" {
  description = "Account ID for the private endpoint owner."
  value       = azurerm_cognitive_account.this.id
}

output "deployment_id" {
  description = "Deployment resource ID or null."
  value       = one(azurerm_cognitive_deployment.this[*].id)
}

output "project_id" {
  description = "Scope for reviewed project grants."
  value       = azurerm_cognitive_account_project.this.id
}

output "project_name" {
  description = "Project for the consumer handover."
  value       = azurerm_cognitive_account_project.this.name
}
