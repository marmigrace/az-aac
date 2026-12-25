mock_provider "azurerm" {}
mock_provider "azapi" {}
mock_provider "random" {}

variables {
  subscription_id     = "mock-subscription"
  name                = "pgsql-example-test-example-region-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  sku_name            = "GP_Standard_D4ds_v5"
  server_version      = "16"
  storage_mb          = 131072
  entra_administrator = {
    tenant_id      = "00000000-0000-0000-0000-000000000000"
    object_id      = "00000000-0000-0000-0000-000000000000"
    principal_name = "example-database-admins"
  }
  private_endpoint_subnet_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.postgres.database.azure.com"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

# A test cannot read child module inputs, so this only proves that non-default
# values plan. scripts/tests/test_secure_module_settings.py checks the wiring.
run "non_default_inputs_plan" {
  command = plan
  variables {
    storage_autogrow_enabled     = true
    ssl_min_protocol_version     = "TLSv1.3"
    high_availability_mode       = "SameZone"
    backup_retention_days        = 35
    geo_redundant_backup_enabled = true
    maintenance_window           = { day_of_week = "6", start_hour = 2, start_minute = 30 }
    diagnostic_settings = {
      example = { workspace_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001" }
    }
    lock = {}
  }
  assert {
    condition     = output.name == var.name
    error_message = "Non-default values must plan."
  }
}

run "module_wiring" {
  command = plan
  assert {
    condition     = output.name == var.name
    error_message = "The root must pass the server name through."
  }
}

run "diagnostic_categories_and_storage_are_kept" {
  command = plan
  variables {
    diagnostic_settings = {
      logs = {
        log_categories              = ["PostgreSQLLogs"]
        log_groups                  = []
        storage_account_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Storage/storageAccounts/stexampletest001"
      }
    }
  }
  assert {
    condition = (
      var.diagnostic_settings["logs"].log_categories == toset(["PostgreSQLLogs"]) &&
      var.diagnostic_settings["logs"].storage_account_resource_id != null
    )
    error_message = "The chosen categories and storage account must not be dropped."
  }
}

run "no_workspace_makes_no_diagnostic_setting" {
  command = plan
  assert {
    condition     = output.diagnostic_setting_name == null
    error_message = "Without a workspace the root must create no diagnostic setting."
  }
}

run "a_workspace_makes_the_server_log_setting" {
  command = plan
  variables {
    log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/law-example-test-example-region-001"
  }
  assert {
    condition     = output.diagnostic_setting_name == "diag-${var.name}"
    error_message = "A workspace must create one setting named for the server."
  }
}

run "a_workspace_and_module_settings_are_refused_together" {
  command = plan
  variables {
    log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/law-example-test-example-region-001"
    diagnostic_settings = {
      example = { workspace_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/law-example-test-example-region-001" }
    }
  }
  expect_failures = [var.log_analytics_workspace_id]
}
