output "private_endpoint_id" {
  description = "Endpoint for the approved network path."
  value       = module.service.private_endpoint_id
}

output "clustering" {
  description = "Cluster protocol required by clients."
  value       = module.service.clustering
}

output "sku" {
  description = "Cache service size."
  value       = module.service.sku
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
