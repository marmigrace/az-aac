# Only a mocked plan. All identifiers and hostnames are synthetic.
mock_provider "azurerm" {
  mock_data "azurerm_client_config" {
    defaults = { subscription_id = "00000000-0000-0000-0000-000000000000" }
  }
}

variables {
  api_management_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-lab/providers/Microsoft.ApiManagement/service/apim-lab"
  api_name          = "lab-chat"
  tenant_id         = "00000000-0000-0000-0000-000000000001"
  client_id         = "00000000-0000-0000-0000-000000000002"
  audience          = "00000000-0000-0000-0000-000000000003"
  deployment_name   = "lab-model"
  api_version       = "2024-10-21"
  calls_per_minute  = 1
  calls_per_day     = 10
  backend_host      = "synthetic.openai.azure.com"
  subscription_id   = "00000000-0000-0000-0000-000000000000"
}

run "AIG_STD_001_policy_on_existing_api" {
  command = plan
  assert {
    condition     = output.api_name == "lab-chat" && length(output.policy_sha256) == 64
    error_message = "Verify API name and policy digest."
  }
}

run "AIG_STD_001_other_subscription" {
  command = plan
  variables {
    subscription_id = "00000000-0000-0000-0000-000000000009"
  }
  expect_failures = [var.api_management_id]
}
