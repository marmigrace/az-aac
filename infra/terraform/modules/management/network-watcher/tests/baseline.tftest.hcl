# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
}
variables {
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

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_network_watcher_flow_log.this.tags == var.tags
    error_message = "Apply the supplied tags to every resource that supports them."
  }
}

run "NW_STD_002_vnet_logging" {
  command = plan

  assert {
    condition     = azurerm_network_watcher_flow_log.this.enabled && azurerm_network_watcher_flow_log.this.network_watcher_name == var.network_watcher_name && azurerm_network_watcher_flow_log.this.target_resource_id == var.virtual_network_id && azurerm_network_watcher_flow_log.this.storage_account_id == var.storage_account_id && azurerm_network_watcher_flow_log.this.retention_policy[0].enabled && azurerm_network_watcher_flow_log.this.retention_policy[0].days == 1 && azurerm_network_watcher_flow_log.this.version == 2
    error_message = "Keep the selected whole network, dedicated account and retention."
  }
}

run "maximum_retention" {
  command = plan
  variables { retention_days = 365 }
  assert {
    condition     = azurerm_network_watcher_flow_log.this.retention_policy[0].days == 365
    error_message = "Allow the profile maximum."
  }
}

run "reject_missing_tags" {
  command = plan
  variables { tags = { owner = "test" } }
  expect_failures = [var.tags]
}

run "reject_blank_owner" {
  command = plan
  variables { tags = { owner = " ", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_duplicate_tag_case" {
  command = plan
  variables { tags = { OWNER = "other", owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_invalid_name" {
  command = plan
  variables { name = "x" }
  expect_failures = [var.name]
}

run "reject_group_path" {
  command = plan
  variables { resource_group_name = "bad/group" }
  expect_failures = [var.resource_group_name]
}

run "reject_empty_location" {
  command = plan
  variables { location = " " }
  expect_failures = [var.location]
}

run "reject_unreviewed_storage" {
  command = plan
  variables { dedicated_storage_confirmed = false }
  expect_failures = [azurerm_network_watcher_flow_log.this]
}

run "reject_unlimited_retention" {
  command = plan
  variables { retention_days = 0 }
  expect_failures = [var.retention_days]
}

run "reject_long_retention" {
  command = plan
  variables { retention_days = 366 }
  expect_failures = [var.retention_days]
}

run "reject_fraction" {
  command = plan
  variables { retention_days = 1.5 }
  expect_failures = [var.retention_days]
}

run "reject_subnet" {
  command = plan
  variables { virtual_network_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/test" }
  expect_failures = [var.virtual_network_id]
}

run "reject_security_group" {
  command = plan
  variables { virtual_network_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/networkSecurityGroups/nsg-example" }
  expect_failures = [var.virtual_network_id]
}

run "reject_container" {
  command = plan
  variables { storage_account_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Storage/storageAccounts/stexampletest001/blobServices/default/containers/demo" }
  expect_failures = [var.storage_account_id]
}
