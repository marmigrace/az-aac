mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_databricks_workspace" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Databricks/workspaces/dataexample" }
  }
}

variables {
  subscription_id            = "00000000-0000-0000-0000-000000000000"
  name                       = "dataexample"
  resource_group_name        = "rg-example"
  location                   = "example"
  tags                       = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  virtual_network_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example"
  host_subnet_name           = "snet-host"
  container_subnet_name      = "snet-container"
  access_connector_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Databricks/accessConnectors/connector-example"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.azuredatabricks.net"
}

run "inspect_service_contract" {
  command = plan
  assert {
    condition     = output.tier == "premium" && !output.public_network_access_enabled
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
