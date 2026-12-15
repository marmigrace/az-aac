# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
}
variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "ddos-protection-test"
  resource_group_name = "rg-example-test-001"
  location            = "examplelocation"
  tags                = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  action_group_id     = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Insights/actionGroups/ag-example"
  public_ip_ids       = { one = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a", two = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-b" }
}

run "root_handover" {
  command = plan

  assert {
    condition     = length(output.alert_ids) == 2 && contains(keys(output.alert_ids), "two")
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
