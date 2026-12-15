output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_cognitive_account.this.id
}

output "name" {
  description = "Resolved service name."
  value       = azurerm_cognitive_account.this.name
}

output "kind" {
  description = "Single service kind."
  value       = azurerm_cognitive_account.this.kind
}

output "custom_subdomain_name" {
  description = "Subdomain for private DNS planning."
  value       = azurerm_cognitive_account.this.custom_subdomain_name
}
