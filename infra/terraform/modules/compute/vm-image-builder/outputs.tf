output "id" {
  description = "Deployment record ID, distinct from the nested Azure resource."
  value       = azurerm_resource_group_template_deployment.this.id
}

output "template_name" {
  description = "Name of the resource declared in the template."
  value       = jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].name
}

output "image_version" {
  description = "Exact source version in the template."
  value       = jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.source.version
}
