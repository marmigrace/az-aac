output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_function_app_flex_consumption.this.id
}

output "name" {
  description = "Resolved service name."
  value       = azurerm_function_app_flex_consumption.this.name
}

output "plan_id" {
  description = "Flex Consumption plan ID."
  value       = azurerm_service_plan.hosting.id
}

output "maximum_instance_count" {
  description = "Configured scale limit."
  value       = azurerm_function_app_flex_consumption.this.maximum_instance_count
}
