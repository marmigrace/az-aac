# Only a mocked plan. All identifiers and hostnames are synthetic.
mock_provider "azurerm" {}

variables {
  name                = "sample-test-001"
  location            = "exampleregion"
  resource_group_name = "rg-sample-test-001"
  tags                = { "owner" : "lab", "cost_centre" : "shared", "environment" : "test", "data_classification" : "synthetic" }
  project_name        = "consumer"
  subscription_id     = "00000000-0000-0000-0000-000000000000"
}

run "FND_STD_012_project_only" {
  command = plan
  assert {
    condition     = output.project_name == "consumer" && output.deployment_id == null
    error_message = "The example defaults to a named project without a deployment."
  }
}

run "FND_STD_003_subscription_shape" {
  command = plan
  variables {
    subscription_id = "bad"
  }
  expect_failures = [var.subscription_id]
}
