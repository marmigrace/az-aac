# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_nat_gateway" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/natGateways/nat-gateway-test" }
  }
  mock_resource "azurerm_public_ip" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a" }
  }
}
variables {
  subscription_id      = "00000000-0000-0000-0000-000000000000"
  name                 = "nat-gateway-test"
  resource_group_name  = "rg-example-test-001"
  location             = "examplelocation"
  tags                 = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  public_ip_name       = "pip-example-a"
  idle_timeout_minutes = 4
}

run "root_handover" {
  command = plan

  assert {
    condition     = output.id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/natGateways/nat-gateway-test" && output.public_ip_id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a"
    error_message = "The example must return the resource contract from the module."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}
