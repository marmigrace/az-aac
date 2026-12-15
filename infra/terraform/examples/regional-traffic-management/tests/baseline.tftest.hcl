# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_lb" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/loadBalancers/lb-example" }
  }
  mock_resource "azurerm_lb_backend_address_pool" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/loadBalancers/lb-example/backendAddressPools/servers" }
  }
  mock_resource "azurerm_lb_probe" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/loadBalancers/lb-example/probes/tcp-443" }
  }
}
variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "regional-traffic-management-test"
  resource_group_name = "rg-example-test-001"
  location            = "examplelocation"
  tags                = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/clients"
}

run "root_handover" {
  command = plan

  assert {
    condition     = output.backend_pool_id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/loadBalancers/lb-example/backendAddressPools/servers" && output.id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/loadBalancers/lb-example"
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
