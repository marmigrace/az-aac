output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "name" {
  description = "Resolved service name."
  value       = module.service.name
}

output "soft_delete_retention_days" {
  description = "Recovery window selected at creation."
  value       = module.service.soft_delete_retention_days
}
