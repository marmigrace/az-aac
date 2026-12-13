output "app_fqdn" {
  description = "Stable app host name to test from the client network."
  value       = module.container_apps.app_fqdn
}

output "app_id" {
  description = "Container app resource ID."
  value       = module.container_apps.app_id
}

output "diagnostic_setting_id" {
  description = "Environment log export identifier."
  value       = module.container_apps.diagnostic_setting_id
}

output "environment_id" {
  description = "Container Apps environment resource ID."
  value       = module.container_apps.environment_id
}

output "image" {
  description = "Exact image reference from the app template."
  value       = module.container_apps.image
}

output "latest_revision_name" {
  description = "Latest revision reported by the service. Verify its health before release."
  value       = module.container_apps.latest_revision_name
}

output "private_endpoint_id" {
  description = "Workload private endpoint ID for connection checks."
  value       = module.container_apps.private_endpoint_id
}
