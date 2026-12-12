# Synthetic identifiers only. All runs plan against the mock provider.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_api_management" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ApiManagement/service/apim-example-test"
    }
  }
}

variables {
  subscription_id            = "00000000-0000-0000-0000-000000000000"
  resource_group_name        = "rg-example"
  location                   = "example"
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-example"
  tags                       = { cost_centre = "shared", environment = "test", owner = "platform", data_classification = "internal" }
  subnet_id                  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  name                       = "apim-example-test"
  publisher_name             = "Example platform"
  publisher_email            = "platform@example.org"
}

run "APIM_STD_002_internal_service_interface" {
  command = plan
  assert {
    condition = (output.service_id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ApiManagement/service/apim-example-test" &&
      output.name == var.name &&
      output.network_type == "Internal" &&
      output.sku_name == "Developer_1" &&
    output.resource_group_name == var.resource_group_name)
    error_message = "The example must expose an internal Developer instance."
  }
}

run "refuse_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}

run "APIM_STD_002_reject_subnet_in_another_subscription" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}
