output "id" {
  description = "Plan ID to supply to the virtual network owner."
  value       = azurerm_network_ddos_protection_plan.this.id
}

output "alert_ids" {
  description = "Alert IDs keyed by public address label."
  value       = { for k, rule in azurerm_monitor_metric_alert.attack : k => rule.id }
}
