# Only plan against the AzureRM mock. All identifiers and endpoints are synthetic.
mock_provider "azurerm" {
  override_during = plan
}

variables {
  subscription_id   = "00000000-0000-0000-0000-000000000000"
  name              = "vgw-example-test-001"
  location          = "example-region"
  gateway_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/GatewaySubnet"
  public_ip_ids = [
    "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/publicIPAddresses/pip-example-test-001",
    "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/publicIPAddresses/pip-example-test-002"
  ]
  resource_group_name = "rg-example-test-example-region-001"
  tags = {
    owner               = "platform"
    environment         = "test"
    cost_centre         = "shared"
    data_classification = "internal"
  }
}

run "HYC_STD_008_root_handover" {
  command = plan

  assert {
    condition     = output.public_ip_ids[0] == var.public_ip_ids[0] && output.public_ip_ids[1] == var.public_ip_ids[1]
    error_message = "The example lost a required module output."
  }
}

run "invalid_subscription" {
  command = plan
  variables { subscription_id = "placeholder" }
  expect_failures = [var.subscription_id]
}

run "HYC_STD_008_different_subnet_subscription" {
  command = plan
  variables {
    gateway_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000009/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/GatewaySubnet"
  }
  expect_failures = [var.subscription_id]
}

run "HYC_STD_008_different_ip_subscription" {
  command = plan
  variables {
    public_ip_ids = [
      "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/publicIPAddresses/pip-example-test-001",
      "/subscriptions/00000000-0000-0000-0000-000000000009/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/publicIPAddresses/pip-example-test-002"
    ]
  }
  expect_failures = [var.subscription_id]
}
