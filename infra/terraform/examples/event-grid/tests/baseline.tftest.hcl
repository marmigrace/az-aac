mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "egns-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  topic_name          = "orders-example"
  capacity            = 1
  retention_days      = 7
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
    condition     = output.name == "egns-example-test-aue-001" && output.topic_name == "orders-example"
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
