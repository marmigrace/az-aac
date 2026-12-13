mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_storage_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/dataexample" }
  }
}

variables {
  subscription_id            = "00000000-0000-0000-0000-000000000000"
  name                       = "dataexample"
  resource_group_name        = "rg-example"
  location                   = "example"
  tags                       = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  blob_zone_id               = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net"
  dfs_zone_id                = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.dfs.core.windows.net"
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-example"
  recovery_decision_ref      = "change-example-23"
  recovery_test_ref          = "change-example-23"
}

run "inspect_service_contract" {
  command = plan
  assert {
    condition     = output.hierarchical_namespace && length(output.private_endpoint_ids) == 2
    error_message = "The example must return the selected service profile."
  }
}

run "refuse_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}

run "refuse_cross_subscription_attachment" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}
