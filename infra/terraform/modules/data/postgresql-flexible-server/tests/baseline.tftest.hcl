# IDs are placeholders. Mock providers make no Azure calls.
#
# The Azure Verified Module outputs its private endpoints but not the server's
# settings, so a terraform test cannot assert the server itself. Runs named
# PG_STD_... assert only what the module outputs. The server settings for
# PG-STD-001, 003, 004, 005 and 008 are asserted on the planned server by
# infra/policy-as-code/opa/tests/test_postgresql_planned_server.py.
mock_provider "azurerm" {
  mock_resource "azurerm_postgresql_flexible_server" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.DBforPostgreSQL/flexibleServers/pgsql-example-test-example-region-001"
    }
  }
}
mock_provider "azapi" {}
mock_provider "random" {}

variables {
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

# Reads the module's own locals, which main.tf sets, so it checks that the
# inputs feed those locals and nothing more. It does not show what the server
# has: the OPA test on the planned server does that.
run "defaults_feed_module_locals" {
  command = plan
  assert {
    condition = (
      local.authentication.active_directory_auth_enabled == true &&
      local.authentication.password_auth_enabled == false &&
      local.high_availability.mode == "ZoneRedundant" &&
      local.private_endpoints["server"].subnet_resource_id == var.private_endpoint_subnet_id &&
      local.ad_administrator["primary"].principal_type == "Group"
    )
    error_message = "Locals: Entra only, zone redundant and reached by private endpoint."
  }
  assert {
    condition     = var.enable_telemetry == false && var.backup_retention_days == 7 && var.geo_redundant_backup_enabled == false
    error_message = "Variable defaults: telemetry is off and backup settings are explicit."
  }
  assert {
    condition     = var.maintenance_window == null
    error_message = "Variable default: Azure's system-managed maintenance schedule is the default."
  }
}

run "private_endpoint_name" {
  command = plan
  assert {
    condition     = local.private_endpoints["server"].name == "pep-${var.name}"
    error_message = "The private endpoint is named pep-<server name>."
  }
}

run "PG_STD_002_private_endpoint_with_private_dns" {
  command = apply
  assert {
    condition     = length(module.server.private_endpoints) == 1
    error_message = "PG-STD-002: expected exactly one private endpoint."
  }
  assert {
    condition     = alltrue([for pe in values(module.server.private_endpoints) : pe.subnet_id == var.private_endpoint_subnet_id && contains(pe.private_service_connection[0].subresource_names, "postgresqlServer")])
    error_message = "PG-STD-002: the private endpoint must connect to the server from the subnet supplied."
  }
  assert {
    condition     = alltrue([for pe in values(module.server.private_endpoints) : try(contains(pe.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id), false)])
    error_message = "PG-STD-002: the private endpoint must register in the private DNS zone supplied."
  }
}

run "PG_STD_008_private_endpoint_tagged" {
  command = apply
  assert {
    condition     = length(module.server.private_endpoints) == 1 && alltrue([for pe in values(module.server.private_endpoints) : alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(pe.tags[key])) > 0, false)])])
    error_message = "PG-STD-008: the private endpoint needs non-blank cost_centre, owner, environment and data_classification tags."
  }
}

run "old_tls_rejected" {
  command = plan
  variables { ssl_min_protocol_version = "TLSv1.1" }
  expect_failures = [var.ssl_min_protocol_version]
}

run "old_server_version_rejected" {
  command = plan
  variables { server_version = "14" }
  expect_failures = [var.server_version]
}

run "bad_maintenance_day" {
  command = plan
  variables { maintenance_window = { day_of_week = "7", start_hour = 0, start_minute = 0 } }
  expect_failures = [var.maintenance_window]
}

run "bad_maintenance_hour" {
  command = plan
  variables { maintenance_window = { day_of_week = "0", start_hour = 24, start_minute = 0 } }
  expect_failures = [var.maintenance_window]
}

run "bad_maintenance_minute" {
  command = plan
  variables { maintenance_window = { day_of_week = "0", start_hour = 0, start_minute = 60 } }
  expect_failures = [var.maintenance_window]
}

run "bad_principal_type" {
  command = plan
  variables {
    entra_administrator = {
      tenant_id      = "00000000-0000-0000-0000-000000000000"
      object_id      = "00000000-0000-0000-0000-000000000000"
      principal_name = "example-database-admins"
      principal_type = "Application"
    }
  }
  expect_failures = [var.entra_administrator]
}

# Input check: these non-default values pass validation and reach the local
# that main.tf passes to the module. It does not read the server.
run "input_non_default_values_accepted" {
  command = plan
  variables {
    server_version           = "15"
    ssl_min_protocol_version = "TLSv1.3"
    storage_autogrow_enabled = true
    maintenance_window       = { day_of_week = "6", start_hour = 23, start_minute = 59 }
  }
  assert {
    condition     = local.server_configuration["ssl_min_protocol_version"].config == "TLSv1.3" && local.server_configuration["require_secure_transport"].config == "on"
    error_message = "TLS 1.3 must be selectable with encrypted connections still required."
  }
}

# Input check: null is accepted and gives a null local. It does not read the
# server.
run "input_high_availability_null_accepted" {
  command = plan
  variables { high_availability_mode = null }
  assert {
    condition     = local.high_availability == null
    error_message = "High availability must be removable for non-production."
  }
}

# The lock cannot be read from the module's outputs, so these check only the
# input. The default is no lock; PG-STD-007 needs the caller to set one.
run "lock_input_empty_object_accepted" {
  command = plan
  variables { lock = {} }
  assert {
    condition     = var.lock.kind == "CanNotDelete"
    error_message = "Lock input: an empty object must default to CanNotDelete. This does not prove the lock is planned."
  }
}

run "lock_read_only_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

run "burstable_rejected" {
  command = plan
  variables { sku_name = "B_Standard_B1ms" }
  expect_failures = [var.sku_name]
}

run "short_retention" {
  command = plan
  variables { backup_retention_days = 1 }
  expect_failures = [var.backup_retention_days]
}

run "bad_subnet" {
  command = plan
  variables { private_endpoint_subnet_id = "example" }
  expect_failures = [var.private_endpoint_subnet_id]
}

run "PG_STD_008_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

# Input check: the diagnostic setting passes validation with its categories and
# storage account. It does not read the setting the module creates.
run "input_diagnostic_categories_and_storage_accepted" {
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

run "diagnostic_categories_and_groups_rejected" {
  command = plan
  variables {
    diagnostic_settings = {
      logs = {
        log_categories        = ["PostgreSQLLogs"]
        workspace_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
      }
    }
  }
  expect_failures = [var.diagnostic_settings]
}
