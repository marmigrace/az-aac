output "id" {
  description = "Registry resource ID, for external private endpoint and role assignments."
  value       = azurerm_container_registry.this.id
}

output "name" {
  description = "Registry name."
  value       = azurerm_container_registry.this.name
}

output "login_server" {
  description = "Registry login server; clients still need private DNS and network access."
  value       = azurerm_container_registry.this.login_server
}
