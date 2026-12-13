resource "azurerm_network_watcher_flow_log" "this" {
  name                 = var.name
  resource_group_name  = var.resource_group_name
  network_watcher_name = var.network_watcher_name
  location             = var.location
  target_resource_id   = var.virtual_network_id
  storage_account_id   = var.storage_account_id
  enabled              = true
  version              = 2
  tags                 = var.tags

  retention_policy {
    enabled = true
    days    = var.retention_days
  }

  lifecycle {
    precondition {
      condition     = var.dedicated_storage_confirmed
      error_message = "Confirm a dedicated empty account with no existing lifecycle rules at onboarding."
    }
  }
}
