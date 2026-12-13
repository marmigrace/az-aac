mock_provider "azurerm" {}

variables {
  subscription_id      = "00000000-0000-0000-0000-000000000000"
  name                 = "afw-example-test"
  resource_group_name  = "rg-example-test"
  location             = "eastus"
  subnet_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-test/subnets/AzureFirewallSubnet"
  public_ip_address_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/publicIPAddresses/pip-example-test"
  firewall_policy_id   = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/firewallPolicies/afwp-example-test"
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
    purpose             = "inspection"
  }
}

run "example_wiring" {
  command = plan
  assert {
    condition     = output.name == var.name && output.firewall_policy_id == var.firewall_policy_id
    error_message = "Expose the requested resource name and expected policy configuration."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables {
    subscription_id = "invalid"
  }
  expect_failures = [var.subscription_id]
}
