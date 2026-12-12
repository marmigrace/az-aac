mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "afwp-example-test"
  resource_group_name = "rg-example-test"
  location            = "eastus"
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
    purpose             = "inspection"
  }
}

run "example_wiring" {
  command = plan
  assert {
    condition     = output.name == var.name && output.sku == "Standard" && output.threat_intelligence_mode == "Deny"
    error_message = "Expose the requested resource name and expected policy configuration."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables {
    subscription_id = "invalid"
  }
  expect_failures = [var.subscription_id]
}
