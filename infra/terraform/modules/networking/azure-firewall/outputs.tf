output "id" {
  description = "Azure resource ID."
  value       = azurerm_firewall.this.id
}

output "name" {
  description = "Resource name."
  value       = azurerm_firewall.this.name
}

output "private_ip_address" {
  description = "Firewall private address. Verify it before changing routes."
  value       = azurerm_firewall.this.ip_configuration[0].private_ip_address
}

output "firewall_policy_id" {
  description = "Policy ID associated with the firewall."
  value       = azurerm_firewall.this.firewall_policy_id
}
