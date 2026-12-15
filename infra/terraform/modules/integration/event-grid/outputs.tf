output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_eventgrid_namespace.this.id
}

output "name" {
  description = "Resolved service name."
  value       = azurerm_eventgrid_namespace.this.name
}

output "topic_id" {
  description = "Namespace topic resource ID for subscriber onboarding."
  value       = azurerm_eventgrid_namespace_topic.events.id
}

output "topic_name" {
  description = "Namespace topic name."
  value       = azurerm_eventgrid_namespace_topic.events.name
}
