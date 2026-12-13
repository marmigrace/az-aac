output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_linux_web_app.this.id
}

output "name" {
  description = "Resolved service name."
  value       = azurerm_linux_web_app.this.name
}

output "plan_id" {
  description = "Resource ID for worker monitoring."
  value       = azurerm_service_plan.hosting.id
}

output "worker_count" {
  description = "Initial Premium worker count."
  value       = azurerm_service_plan.hosting.worker_count
}
