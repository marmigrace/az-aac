mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "app-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  plan_name           = "asp-example-test-aue-001"
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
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
    condition     = output.name == "app-example-test-aue-001" && output.worker_count == 3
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

run "reject_cross_subscription" {
  command = plan
  variables {
    subscription_id = "00000000-0000-0000-0000-000000000009"
  }
  expect_failures = [var.subscription_id]
}
