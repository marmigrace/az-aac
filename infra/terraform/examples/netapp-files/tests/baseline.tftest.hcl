mock_provider "azurerm" {
}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "dataexample"
  resource_group_name = "rg-example"
  location            = "example"
  tags                = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  pool_name           = "poolexample"
  pool_size_tib       = 4
}

run "inspect_service_contract" {
  command = plan
  assert {
    condition     = output.service_level == "Premium" && output.pool_size_tib == 4
    error_message = "The example must return the selected service profile."
  }
}

run "refuse_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}
