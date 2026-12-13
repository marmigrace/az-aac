output "deployment_id" {
  description = "Deployment record ID, separate from the Workspace."
  value       = module.this.deployment_id
}

output "id" {
  description = "Workspace ID returned by the deployment."
  value       = module.this.id
}

output "mode" {
  description = "Incremental deployment mode."
  value       = module.this.mode
}
