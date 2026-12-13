output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_dev_test_schedule.this.id
}

output "lab_name" {
  description = "Existing lab affected by this schedule."
  value       = azurerm_dev_test_schedule.this.lab_name
}

output "shutdown_utc" {
  description = "Planned shutdown time in UTC."
  value       = azurerm_dev_test_schedule.this.daily_recurrence[0].time
}
