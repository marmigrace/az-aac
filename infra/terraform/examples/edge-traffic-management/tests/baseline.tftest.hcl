# Only plan against the AzureRM mock. All identifiers and endpoints are synthetic.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_traffic_manager_profile" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/trafficManagerProfiles/traf-example-test-001" }
  }
}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "traf-example-test-001"
  endpoints           = { primary = "one.example.test", secondary = "two.example.test" }
  probe_path          = "/ready"
  resource_group_name = "rg-example-test-example-region-001"
  tags = {
    owner               = "platform"
    environment         = "test"
    cost_centre         = "shared"
    data_classification = "internal"
  }
}

run "EDGE_STD_008_root_handover" {
  command = plan

  assert {
    condition     = output.priorities.primary == 1 && output.priorities.secondary == 2
    error_message = "The example lost a required module output."
  }
}

run "invalid_subscription" {
  command = plan
  variables { subscription_id = "placeholder" }
  expect_failures = [var.subscription_id]
}
