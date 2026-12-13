output "private_endpoint_id" {
  description = "Endpoint for the approved network path."
  value       = azurerm_private_endpoint.service.id
}

output "tier" {
  description = "Selected workspace tier."
  value       = azurerm_databricks_workspace.this.sku
}

output "public_network_access_enabled" {
  description = "Whether the workspace allows public access."
  value       = azurerm_databricks_workspace.this.public_network_access_enabled
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_databricks_workspace.this.id
}
