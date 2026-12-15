output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "name" {
  description = "Resolved service name."
  value       = module.service.name
}

output "sku_name" {
  description = "Account pricing tier."
  value       = module.service.sku_name
}
