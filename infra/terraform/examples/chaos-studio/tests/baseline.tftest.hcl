# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_resource_group_template_deployment" {
    defaults = {
      output_content = "{\"workspaceId\": {\"type\": \"String\", \"value\": \"/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Chaos/workspaces/chaos-studio-test\"}}"
    }
  }
}
variables {
  subscription_id          = "00000000-0000-0000-0000-000000000000"
  name                     = "chaos-studio-test"
  resource_group_name      = "rg-example-test-001"
  location                 = "japaneast"
  tags                     = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  isolated_group_confirmed = true
}

run "root_handover" {
  command = plan

  assert {
    condition     = output.mode == "Incremental" && output.id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Chaos/workspaces/chaos-studio-test"
    error_message = "The example must return the resource contract from the module."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}
