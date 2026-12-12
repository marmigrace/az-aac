# Plan only. Overrides expose the target IDs so tests check resource wiring.
mock_provider "azurerm" {
  override_during = plan

  mock_resource "azurerm_mssql_server" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Sql/servers/sql-example"
    }
  }

  mock_resource "azurerm_mssql_database" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Sql/servers/sql-example/databases/sqldb-example"
    }
  }
}

variables {
  subscription_id            = "00000000-0000-0000-0000-000000000000"
  resource_group_name        = "rg-example"
  location                   = "exampleregion"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-endpoints"
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-test"
  tags = {
    cost_centre         = "example"
    owner               = "example"
    environment         = "test"
    data_classification = "internal"
  }
  server_name           = "sql-example"
  database_name         = "sqldb-example"
  backup_retention_days = 7
  private_dns_zone_id   = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.database.windows.net"
  entra_administrator = {
    login_username = "sql-admins"
    object_id      = "00000000-0000-0000-0000-000000000000"
    tenant_id      = "00000000-0000-0000-0000-000000000000"
  }
}

run "SQL_STD_001_database_on_new_server" {
  command = plan
  assert {
    condition     = output.database_id == "${output.server_id}/databases/${output.database_name}" && output.database_name == "sqldb-example"
    error_message = "Export the database and server identities for read-back."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "tenant-name" }
  expect_failures = [var.subscription_id]
}
