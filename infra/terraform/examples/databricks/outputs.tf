output "private_endpoint_id" {
  description = "Endpoint for the approved network path."
  value       = module.service.private_endpoint_id
}

output "tier" {
  description = "Selected workspace tier."
  value       = module.service.tier
}

output "public_network_access_enabled" {
  description = "Whether the workspace allows public access."
  value       = module.service.public_network_access_enabled
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
