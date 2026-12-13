output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "name" {
  description = "Resolved service name."
  value       = module.service.name
}

output "pool_allocation_mode" {
  description = "Pool allocation mode for capacity planning."
  value       = module.service.pool_allocation_mode
}
