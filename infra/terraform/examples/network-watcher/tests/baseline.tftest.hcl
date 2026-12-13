# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
}
variables {
  subscription_id             = "00000000-0000-0000-0000-000000000000"
  name                        = "network-watcher-test"
  resource_group_name         = "rg-example-test-001"
  location                    = "examplelocation"
  tags                        = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  network_watcher_name        = "NetworkWatcher_examplelocation"
  virtual_network_id          = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001"
  storage_account_id          = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Storage/storageAccounts/stexampletest001"
  dedicated_storage_confirmed = true
  retention_days              = 1
}

run "root_handover" {
  command = plan

  assert {
    condition     = output.target_resource_id == var.virtual_network_id && output.retention_days == 1
    error_message = "The example must return the resource contract from the module."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}

run "reject_other_subscription" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}
