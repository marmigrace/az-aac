output "pool_id" {
  description = "Capacity pool resource ID for a separate volume design."
  value       = module.service.pool_id
}

output "pool_size_tib" {
  description = "Provisioned capacity in TiB."
  value       = module.service.pool_size_tib
}

output "service_level" {
  description = "Pool performance tier."
  value       = module.service.service_level
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
