output "app_fqdn" {
  description = "Stable app host name to test from the client network."
  value       = azurerm_container_app.this.ingress[0].fqdn
}

output "app_id" {
  description = "Container app resource ID."
  value       = azurerm_container_app.this.id
}

output "diagnostic_setting_id" {
  description = "Environment log export identifier."
  value       = azurerm_monitor_diagnostic_setting.this.id
}

output "environment_id" {
  description = "Container Apps environment resource ID."
  value       = azurerm_container_app_environment.this.id
}

output "image" {
  description = "Exact image reference from the app template."
  value       = azurerm_container_app.this.template[0].container[0].image
}

output "latest_revision_name" {
  description = "Latest revision reported by the service. Verify its health before release."
  value       = azurerm_container_app.this.latest_revision_name
}

output "private_endpoint_id" {
  description = "Workload private endpoint ID for connection checks."
  value       = azurerm_private_endpoint.this.id
}
