# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_monitor_diagnostic_setting" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.KeyVault/vaults/kv-example-test-001|diag-example-audit" }
  }
}
variables {
  subscription_id = "00000000-0000-0000-0000-000000000000"
  name            = "diag-example-audit"
  resource_id     = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.KeyVault/vaults/kv-example-test-001"
  workspace_id    = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.OperationalInsights/workspaces/law-example"
}

run "AZMON_STD_006_enabled_setting" {
  command = plan

  assert {
    condition     = output.diagnostic_setting_id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.KeyVault/vaults/kv-example-test-001|diag-example-audit" && output.name == var.name && local.audit.workspace_id == var.workspace_id && local.audit.resource_id == var.resource_id && one(local.audit.log_categories) == "AuditEvent" && local.audit.destination_type == "Dedicated"
    error_message = "Route the vault audit category to the approved workspace using its resource-specific table."
  }
}

run "reject_other_subscription" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}

run "reject_bad_subscription" {
  command = plan
  variables { subscription_id = "placeholder" }
  expect_failures = [var.subscription_id]
}

run "reject_other_resource_type" {
  command = plan
  variables { resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a" }
  expect_failures = [var.resource_id]
}

run "reject_unapproved_destination_type" {
  command = plan
  variables { workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.KeyVault/vaults/kv-example-test-001" }
  expect_failures = [var.workspace_id]
}

run "reject_invalid_name" {
  command = plan
  variables { name = " " }
  expect_failures = [var.name]
}

run "reject_vault_child" {
  command = plan
  variables { resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.KeyVault/vaults/kv-example-test-001/secrets/example" }
  expect_failures = [var.resource_id]
}

run "reject_bad_vault_name" {
  command = plan
  variables { resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.KeyVault/vaults/kv--example-test-001" }
  expect_failures = [var.resource_id]
}
