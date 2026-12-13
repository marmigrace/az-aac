mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "lab-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  shutdown_utc        = "1900"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "example_contract" {
  command = plan
  assert {
    condition     = output.lab_name == "lab-example-test-aue-001" && output.shutdown_utc == "1900"
    error_message = "Forward the service outputs from the selected profile."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables {
    subscription_id = "bad-id"
  }
  expect_failures = [var.subscription_id]
}
