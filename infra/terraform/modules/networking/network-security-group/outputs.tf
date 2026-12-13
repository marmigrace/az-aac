output "id" {
  description = "ID for the subnet owner's network_security_group_id."
  value       = azurerm_network_security_group.this.id
}
output "name" {
  description = "Network security group name."
  value       = azurerm_network_security_group.this.name
}
output "rule_priorities" {
  description = "Planned custom rule names and priorities, including the two peer denies."
  value       = { for rule in azurerm_network_security_group.this.security_rule : rule.name => rule.priority }
}
