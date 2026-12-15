output "id" {
  description = "Deployment record ID, distinct from the nested Azure resource."
  value       = module.service.id
}

output "template_name" {
  description = "Name of the resource declared in the template."
  value       = module.service.template_name
}

output "image_version" {
  description = "Exact source version in the template."
  value       = module.service.image_version
}
