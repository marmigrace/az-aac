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

output "volume_quotas_gib" {
  description = "Configured protected volume quotas by volume name."
  value       = module.service.volume_quotas_gib
}

output "volume_ids" {
  description = "Volume IDs for the monitoring and recovery inventory."
  value       = module.service.volume_ids
}
