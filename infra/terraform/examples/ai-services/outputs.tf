output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "name" {
  description = "Resolved service name."
  value       = module.service.name
}

output "kind" {
  description = "Single service kind."
  value       = module.service.kind
}

output "custom_subdomain_name" {
  description = "Subdomain for private DNS planning."
  value       = module.service.custom_subdomain_name
}
