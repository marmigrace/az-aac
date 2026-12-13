output "deployment_id" {
  description = "Deployment record ID, separate from the Workspace."
  value       = azurerm_resource_group_template_deployment.workspace.id
}

output "id" {
  description = "Workspace ID returned by the deployment."
  value       = jsondecode(azurerm_resource_group_template_deployment.workspace.output_content).workspaceId.value
}

output "mode" {
  description = "Incremental deployment mode."
  value       = azurerm_resource_group_template_deployment.workspace.deployment_mode
}
