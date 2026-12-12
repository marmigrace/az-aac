# Only a mocked plan. All identifiers and hostnames are synthetic.
mock_provider "azurerm" {}

variables {
  name                = "sample-test-001"
  location            = "exampleregion"
  resource_group_name = "rg-sample-test-001"
  tags                = { "owner" : "lab", "cost_centre" : "shared", "environment" : "test", "data_classification" : "synthetic" }
  replicas            = 2
  partitions          = 1
  subscription_id     = "00000000-0000-0000-0000-000000000000"
}

run "SEA_STD_007_forward_capacity" {
  command = plan
  assert {
    condition     = output.search_units == 2 && output.service_name == "sample-test-001"
    error_message = "Verify the requested name and two dedicated units."
  }
}

run "SEA_STD_007_subscription_shape" {
  command = plan
  variables {
    subscription_id = "bad"
  }
  expect_failures = [var.subscription_id]
}
