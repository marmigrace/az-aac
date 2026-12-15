# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_virtual_wan" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualWans/virtual-wan-test" }
  }
}
variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "virtual-wan-test"
  resource_group_name = "rg-example-test-001"
  location            = "examplelocation"
  tags                = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  hub_name            = "hub-example"
  hub_prefix          = "198.18.0.0/23"
}

run "root_handover" {
  command = plan

  assert {
    condition     = output.id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualWans/virtual-wan-test" && output.hub_prefix == var.hub_prefix
    error_message = "The example must return the resource contract from the module."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}
