# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_data "azurerm_subnet" {
    defaults = {
      id               = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/AzureBastionSubnet"
      address_prefixes = ["192.0.2.0/26"]
    }
  }
}
variables {
  subscription_id             = "00000000-0000-0000-0000-000000000000"
  name                        = "bastion-test"
  resource_group_name         = "rg-example-test-001"
  location                    = "examplelocation"
  tags                        = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  virtual_network_name        = "vnet-example-test-001"
  network_resource_group_name = "rg-example-test-001"
  scale_units                 = 2
}

run "root_handover" {
  command = plan

  assert {
    condition     = output.sku == "Premium" && output.subnet_id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/AzureBastionSubnet"
    error_message = "The example must return the resource contract from the module."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}
