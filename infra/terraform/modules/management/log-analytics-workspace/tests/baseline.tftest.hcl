# IDs are placeholders. Mock providers make no Azure call.
#
# The mock azapi provider answers with the values below, so a run that reads
# output.* shows how the module maps what Azure returns. It cannot show what the
# module sends. The workspace settings sent are asserted on the planned
# workspace by infra/policy-as-code/opa/tests/test_log_analytics_planned_workspace.py.
mock_provider "azurerm" {}
mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-001"
      output = {
        customer_id                         = "11111111-1111-1111-1111-111111111111"
        public_network_access_for_ingestion = "Disabled"
        public_network_access_for_query     = "Disabled"
        retention_in_days                   = 90
        daily_quota_gb                      = 5
        features = {
          disableLocalAuth                            = true
          enableLogAccessUsingOnlyResourcePermissions = false
        }
        sku = { name = "PerGB2018" }
      }
    }
  }
}

variables {
  name              = "log-example-test-001"
  parent_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001"
  location          = "example-region"
  retention_in_days = 90
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "LAW_STD_027_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "LAW_STD_017_retention_read_back" {
  command = apply
  assert {
    condition     = output.retention_in_days == 90
    error_message = "LAW-STD-017: retention must read back as the agreed 90 days."
  }
}

run "LAW_STD_017_retention_below_minimum_rejected" {
  command = plan
  variables { retention_in_days = 29 }
  expect_failures = [var.retention_in_days]
}

run "LAW_STD_017_retention_above_maximum_rejected" {
  command = plan
  variables { retention_in_days = 731 }
  expect_failures = [var.retention_in_days]
}

run "LAW_STD_023_daily_cap_read_back" {
  command = apply
  variables { daily_quota_gb = 5 }
  assert {
    condition     = output.daily_quota_gb == 5
    error_message = "LAW-STD-023: the daily cap must read back as 5 GB."
  }
}

run "LAW_STD_023_daily_cap_zero_rejected" {
  command = plan
  variables { daily_quota_gb = 0 }
  expect_failures = [var.daily_quota_gb]
}

run "outputs_id_and_name_for_diagnostic_settings" {
  command = apply
  assert {
    condition     = output.id == module.workspace.resource_id && endswith(output.id, "/workspaces/${var.name}") && output.name == var.name
    error_message = "The workspace resource ID and name must be output, so other modules can send diagnostic settings to it."
  }
}

run "outputs_customer_id" {
  command = apply
  assert {
    condition     = output.workspace_id == "11111111-1111-1111-1111-111111111111"
    error_message = "The workspace customer ID must be output."
  }
}

run "LAW_STD_016_delete_lock_by_default" {
  command = plan
  assert {
    condition     = output.lock_level == "CanNotDelete"
    error_message = "LAW-STD-016: the module must ask for a CanNotDelete lock unless the caller turns it off."
  }
}

run "LAW_STD_016_read_only_lock_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

run "LAW_STD_010_audit_diagnostic_setting_requested" {
  command = plan
  variables {
    diagnostic_settings = {
      audit = {
        log_categories        = ["Audit"]
        log_groups            = []
        metric_categories     = []
        workspace_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-audit-001"
      }
    }
  }
  assert {
    condition     = output.diagnostic_setting_keys == toset(["audit"])
    error_message = "LAW-STD-010: the audit diagnostic setting must be passed to the workspace."
  }
}

run "diagnostic_categories_and_groups_rejected" {
  command = plan
  variables {
    diagnostic_settings = {
      audit = { log_categories = ["Audit"] }
    }
  }
  expect_failures = [var.diagnostic_settings]
}

run "LAW_STD_018_table_retention_requested" {
  command = plan
  variables {
    tables = {
      audit = { name = "LAQueryLogs", retention_in_days = 30, total_retention_in_days = 365 }
    }
  }
  assert {
    condition     = output.table_settings["audit"].retention_in_days == 30 && output.table_settings["audit"].total_retention_in_days == 365
    error_message = "LAW-STD-018: the table retention and total retention must be passed to the table."
  }
}

run "LAW_STD_024_unknown_table_plan_rejected" {
  command = plan
  variables {
    tables = { noisy = { name = "ContainerLogV2", plan = "Premium" } }
  }
  expect_failures = [var.tables]
}

run "LAW_STD_024_table_plan_requested" {
  command = plan
  variables {
    tables = {
      noisy = { name = "ContainerLogV2", plan = "Basic", total_retention_in_days = 90 }
    }
  }
  assert {
    condition     = output.table_settings["noisy"].plan == "Basic"
    error_message = "LAW-STD-024: the table plan must be passed to the table."
  }
}

run "LAW_STD_018_basic_rejects_analytics_retention" {
  command = plan
  variables {
    tables = { noisy = { name = "ContainerLogV2", plan = "Basic", retention_in_days = 60 } }
  }
  expect_failures = [var.tables]
}

run "LAW_STD_018_table_retention_below_minimum_rejected" {
  command = plan
  variables {
    tables = { audit = { name = "LAQueryLogs", retention_in_days = 3 } }
  }
  expect_failures = [var.tables]
}

run "LAW_STD_018_total_retention_below_retention_rejected" {
  command = plan
  variables {
    tables = { audit = { name = "LAQueryLogs", retention_in_days = 90, total_retention_in_days = 30 } }
  }
  expect_failures = [var.tables]
}

run "application_insights_not_created_by_default" {
  command = apply
  assert {
    condition     = output.application_insights_id == null
    error_message = "Application Insights is optional and must not be created unless asked for."
  }
}

run "application_insights_workspace_based_when_asked" {
  command = apply
  variables {
    application_insights = { name = "appi-example-test-001" }
  }
  assert {
    condition     = output.application_insights_id != null && azurerm_application_insights.this[0].workspace_id == output.id && azurerm_application_insights.this[0].local_authentication_enabled == false
    error_message = "Application Insights must store its data in the workspace and refuse local authentication."
  }
}

run "LAW_STD_002_workspace_permissions_required" {
  command = apply
  assert {
    condition     = output.resource_only_permissions_allowed == false
    error_message = "LAW-STD-002: the access control mode must read back as require workspace permissions."
  }
}

run "LAW_STD_003_local_auth_disabled" {
  command = apply
  assert {
    condition     = output.local_authentication_disabled == true
    error_message = "LAW-STD-003: local authentication must read back as disabled."
  }
}

run "LAW_STD_006_ingestion_public_access_off" {
  command = apply
  assert {
    condition     = output.public_network_access_for_ingestion == "Disabled"
    error_message = "LAW-STD-006: public network access for ingestion must read back Disabled."
  }
}

run "LAW_STD_005_query_public_access_off" {
  command = apply
  assert {
    condition     = output.public_network_access_for_query == "Disabled"
    error_message = "LAW-STD-005: public network access for query must read back Disabled."
  }
}
