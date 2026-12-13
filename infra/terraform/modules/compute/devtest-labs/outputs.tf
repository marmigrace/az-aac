output "id" {
  description = "Azure resource ID for the platform owner."
  value       = azurerm_dev_test_schedule.this.id
}

output "lab_name" {
  description = "Lab affected by this schedule."
  value       = azurerm_dev_test_schedule.this.lab_name
}

output "shutdown_utc" {
  description = "Planned shutdown time in UTC."
  value       = azurerm_dev_test_schedule.this.daily_recurrence[0].time
}

output "managed_lab" {
  description = "Configuration for the optional lab. Null for schedule-only use."
  value = var.new_lab == null ? null : {
    id               = azurerm_dev_test_lab.managed[0].id
    network_id       = azurerm_dev_test_virtual_network.private[0].id
    vm_id            = azurerm_dev_test_linux_virtual_machine.disposable[0].id
    vm_size          = azurerm_dev_test_linux_virtual_machine.disposable[0].size
    count_limit      = tonumber(azurerm_dev_test_policy.limit["LabVmCount"].threshold)
    public_ip_denied = azurerm_dev_test_linux_virtual_machine.disposable[0].disallow_public_ip_address
  }
}
