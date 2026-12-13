mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_mysql_flexible_server" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.DBforMySQL/flexibleServers/dataexample" }
  }
}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "dataexample"
  resource_group_name = "rg-example"
  location            = "example"
  tags                = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  delegated_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/private.mysql.database.azure.com"
  bootstrap_login     = "opsuser"
  bootstrap_password  = "Fixture-Only-123456!"
  password_revision   = 1
  retention_days      = 35
}

run "inspect_service_contract" {
  command = plan
  assert {
    condition     = output.retention_days == 35 && output.engine == "8.4"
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
