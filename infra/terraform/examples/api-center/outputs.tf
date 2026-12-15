output "id" {
  description = "Deployment record ID, distinct from the nested Azure resource."
  value       = module.service.id
}

output "service_name" {
  description = "Name of the resource declared in the template."
  value       = module.service.service_name
}

output "deployment_name" {
  description = "Deployment name for resource reconciliation."
  value       = module.service.deployment_name
}
