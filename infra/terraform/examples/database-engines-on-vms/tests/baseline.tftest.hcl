mock_provider "azurerm" {
}

variables {
  subscription_id    = "00000000-0000-0000-0000-000000000000"
  tags               = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  virtual_machine_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Compute/virtualMachines/vm-example"
  licence_review_ref = "change-example-23"
}

run "inspect_service_contract" {
  command = plan
  assert {
    condition     = output.licence_type == "PAYG" && output.connectivity == "PRIVATE"
    error_message = "The example must return the selected service profile."
  }
}

run "refuse_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}

run "refuse_cross_subscription_attachment" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}
