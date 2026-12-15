resource "azurerm_dev_test_schedule" "this" {
  name                = "LabVmsShutdown"
  lab_name            = var.new_lab == null ? var.name : azurerm_dev_test_lab.managed[0].name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  task_type           = "LabVmsShutdownTask"
  time_zone_id        = "UTC"
  status              = "Enabled"

  daily_recurrence {
    time = var.shutdown_utc
  }

  notification_settings {
    status = "Disabled"
  }
}
