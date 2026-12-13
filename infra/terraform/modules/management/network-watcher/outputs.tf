output "id" {
  description = "Flow log ID."
  value       = azurerm_network_watcher_flow_log.this.id
}

output "target_resource_id" {
  description = "Network under observation."
  value       = azurerm_network_watcher_flow_log.this.target_resource_id
}

output "retention_days" {
  description = "Requested storage retention in days."
  value       = azurerm_network_watcher_flow_log.this.retention_policy[0].days
}
