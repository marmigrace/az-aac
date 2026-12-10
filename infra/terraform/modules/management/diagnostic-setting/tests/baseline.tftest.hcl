# IDs are placeholders. The mock provider makes no Azure calls.
mock_provider "azurerm" {}

variables {
  name         = "diag-example-audit"
  resource_id  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.KeyVault/vaults/kv-example-test-001"
  workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-001"
}

run "KV_STD_011_audit_event_resource_specific" {
  command = apply
  variables {
    enabled                        = true
    log_categories                 = ["AuditEvent"]
    log_analytics_destination_type = "Dedicated"
  }
  assert {
    condition     = length(azurerm_monitor_diagnostic_setting.this) == 1
    error_message = "KV-STD-011: expected one setting."
  }
  assert {
    condition     = [for l in azurerm_monitor_diagnostic_setting.this[0].enabled_log : l.category] == ["AuditEvent"]
    error_message = "KV-STD-011: expected the AuditEvent category."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.this[0].log_analytics_destination_type == "Dedicated"
    error_message = "KV-STD-011: expected resource-specific (Dedicated) tables."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.this[0].target_resource_id == var.resource_id && output.id != null && output.id == output.diagnostic_setting_id
    error_message = "KV-STD-011: setting must target the given resource and return its id."
  }
}

run "disabled_output_is_null" {
  command = plan
  assert {
    condition     = output.id == null && output.diagnostic_setting_id == null && output.name == "diag-example-audit"
    error_message = "Disabled: id and diagnostic_setting_id are null, name is still returned."
  }
}

run "enabled_without_any_category_is_rejected" {
  command = plan
  variables {
    enabled = true
  }
  expect_failures = [var.enabled]
}

run "resource_id_that_is_not_an_azure_id_is_rejected" {
  command = plan
  variables {
    resource_id = "kv-example-test-001"
  }
  expect_failures = [var.resource_id]
}

run "workspace_id_that_is_not_a_workspace_id_is_rejected" {
  command = plan
  variables {
    workspace_id = "log-example-test-001"
  }
  expect_failures = [var.workspace_id]
}

run "name_over_260_characters_is_rejected" {
  command = plan
  variables {
    name = join("", [for i in range(261) : "a"])
  }
  expect_failures = [var.name]
}

run "destination_type_other_than_null_or_dedicated_is_rejected" {
  command = plan
  variables {
    log_analytics_destination_type = "AzureDiagnostics"
  }
  expect_failures = [var.log_analytics_destination_type]
}

run "disabled_creates_nothing" {
  command = plan
  assert {
    condition     = length(azurerm_monitor_diagnostic_setting.this) == 0
    error_message = "With enabled left at its default, the module must create no setting."
  }
}

run "AZMON_STD_006_resource_logs_go_to_the_workspace" {
  command = plan
  variables {
    enabled         = true
    category_groups = ["allLogs"]
  }
  assert {
    condition     = length(azurerm_monitor_diagnostic_setting.this) == 1 && azurerm_monitor_diagnostic_setting.this[0].log_analytics_workspace_id == var.workspace_id
    error_message = "AZMON-STD-006: expected one setting whose destination is the workspace."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.this[0].target_resource_id == var.resource_id && [for l in azurerm_monitor_diagnostic_setting.this[0].enabled_log : l.category_group] == ["allLogs"]
    error_message = "AZMON-STD-006: expected the setting to send the chosen logs from the given resource."
  }
}

run "AZMON_STD_006_destination_that_is_not_a_workspace_is_rejected" {
  command = plan
  variables {
    enabled         = true
    category_groups = ["allLogs"]
    workspace_id    = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.EventHub/namespaces/evhns-example"
  }
  expect_failures = [var.workspace_id]
}

run "AZMON_STD_006_metrics_only_without_resource_logs_is_rejected" {
  command = plan
  variables {
    enabled           = true
    metric_categories = ["AllMetrics"]
  }
  expect_failures = [var.enabled]
}
