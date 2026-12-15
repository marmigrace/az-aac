output "id" {
  description = "Azure resource ID."
  value       = azurerm_firewall_policy.this.id
}

output "name" {
  description = "Resource name."
  value       = azurerm_firewall_policy.this.name
}

output "sku" {
  description = "Policy tier."
  value       = azurerm_firewall_policy.this.sku
}

output "threat_intelligence_mode" {
  description = "Configured threat intelligence mode."
  value       = azurerm_firewall_policy.this.threat_intelligence_mode
}

output "network_rule_collection_group_ids" {
  description = "Reviewed network collection IDs, empty when no flows were requested."
  value       = azurerm_firewall_policy_rule_collection_group.network[*].id
}
