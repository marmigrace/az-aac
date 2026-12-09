# IDs are placeholders. Mock providers make no Azure call.
mock_provider "azurerm" {}
mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-001"
      output = {
        customer_id = "11111111-1111-1111-1111-111111111111"
      }
    }
  }
}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "log-example-test-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  retention_in_days   = 90
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

# A test cannot read child module inputs, so this only proves that non-default
# values plan. The planned-resource tests in the policy folder prove the settings.
run "non_default_inputs_plan" {
  command = plan
  variables {
    daily_quota_gb = 5
    lock           = null
    tables         = { audit = { name = "LAQueryLogs", total_retention_in_days = 365 } }
  }
  assert {
    condition     = output.name == var.name
    error_message = "Non-default values must plan."
  }
}

run "module_wiring" {
  command = apply
  assert {
    condition     = output.name == var.name && endswith(output.id, "/workspaces/${var.name}")
    error_message = "The root must output the workspace name and resource ID."
  }
}
