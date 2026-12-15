output "private_endpoint_id" {
  description = "Endpoint for the approved network path."
  value       = module.service.private_endpoint_id
}

output "node_count" {
  description = "Requested number of cluster nodes."
  value       = module.service.node_count
}

output "disk_encryption_enabled" {
  description = "Requested cluster cache protection."
  value       = module.service.disk_encryption_enabled
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
