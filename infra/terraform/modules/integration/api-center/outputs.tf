output "id" {
  description = "Deployment record ID, distinct from the nested Azure resource."
  value       = azurerm_resource_group_template_deployment.this.id
}

output "service_name" {
  description = "Name of the resource declared in the template."
  value       = jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].name
}

output "deployment_name" {
  description = "Deployment name for resource reconciliation."
  value       = azurerm_resource_group_template_deployment.this.name
}
