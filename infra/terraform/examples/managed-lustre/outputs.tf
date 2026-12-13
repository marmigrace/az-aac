output "sku" {
  description = "Selected storage throughput profile."
  value       = module.service.sku
}

output "capacity_tib" {
  description = "Fixed capacity in TiB."
  value       = module.service.capacity_tib
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
