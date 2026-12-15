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

run "SQL_STD_001_private_connection" {
  command = plan
  assert {
    condition     = !azurerm_mssql_server.this.public_network_access_enabled && azurerm_mssql_server.this.connection_policy == "Proxy"
    error_message = "Block public traffic and use the proxy path."
  }
  assert {
    condition     = azurerm_mssql_database.this.server_id == azurerm_mssql_server.this.id
    error_message = "Place the database on the intended server."
  }
  assert {
    condition     = azurerm_private_endpoint.this.subnet_id == var.private_endpoint_subnet_id
    error_message = "Use the supplied endpoint subnet."
  }
  assert {
    condition     = azurerm_private_endpoint.this.private_service_connection[0].private_connection_resource_id == azurerm_mssql_server.this.id && !azurerm_private_endpoint.this.private_service_connection[0].is_manual_connection
    error_message = "Connect to this resource using automatic approval."
  }
  assert {
    condition     = one(azurerm_private_endpoint.this.private_service_connection[0].subresource_names) == "sqlServer"
    error_message = "Check the Private Link subresource."
  }
  assert {
    condition     = one(azurerm_private_endpoint.this.private_dns_zone_group[0].private_dns_zone_ids) == var.private_dns_zone_id
    error_message = "Attach the supplied private zone."
  }
}

run "SQL_STD_003_entra_only" {
  command = plan
  assert {
    condition     = azurerm_mssql_server.this.azuread_administrator[0].azuread_authentication_only && azurerm_mssql_server.this.azuread_administrator[0].login_username == "sql-admins"
    error_message = "Use only Microsoft Entra authentication."
  }
  assert {
    condition     = azurerm_mssql_server.this.azuread_administrator[0].object_id == var.entra_administrator.object_id && azurerm_mssql_server.this.azuread_administrator[0].tenant_id == var.entra_administrator.tenant_id
    error_message = "Supply the intended administrator and tenant."
  }
}

run "SQL_STD_004_tls_minimum" {
  command = plan
  assert {
    condition     = azurerm_mssql_server.this.minimum_tls_version == "1.2"
    error_message = "Require TLS 1.2 or higher."
  }
}

run "SQL_STD_005_tde" {
  command = plan
  assert {
    condition     = azurerm_mssql_database.this.transparent_data_encryption_enabled
    error_message = "Turn on transparent data encryption."
  }
}

run "SQL_STD_006_export_audit_logs_and_metrics" {
  command = plan
  assert {
    condition     = azurerm_mssql_server_extended_auditing_policy.this.enabled && azurerm_mssql_server_extended_auditing_policy.this.log_monitoring_enabled && azurerm_mssql_server_extended_auditing_policy.this.server_id == azurerm_mssql_server.this.id
    error_message = "Audit all databases on this server."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.audit.target_resource_id == "${azurerm_mssql_server.this.id}/databases/master" && one(azurerm_monitor_diagnostic_setting.audit.enabled_log).category == "SQLSecurityAuditEvents"
    error_message = "Export server audit events through master."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.database.target_resource_id == azurerm_mssql_database.this.id && one(azurerm_monitor_diagnostic_setting.database.enabled_metric).category == "Basic"
    error_message = "Send database metrics."
  }
  assert {
    condition     = toset([for log in azurerm_monitor_diagnostic_setting.database.enabled_log : log.category]) == toset(["Errors", "Deadlocks", "Timeouts"])
    error_message = "Capture database failures."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.audit.log_analytics_workspace_id == var.log_analytics_workspace_id && azurerm_monitor_diagnostic_setting.database.log_analytics_workspace_id == var.log_analytics_workspace_id
    error_message = "Use the designated workspace for both settings."
  }
}

run "SQL_STD_007_express_assessment" {
  command = plan
  assert {
    condition     = azurerm_mssql_server.this.express_vulnerability_assessment_enabled
    error_message = "Require Express vulnerability assessment on the new server."
  }
}

run "SQL_STD_009_zonal_general_purpose" {
  command = plan
  assert {
    condition     = azurerm_mssql_database.this.sku_name == "GP_Gen5_2" && azurerm_mssql_database.this.zone_redundant && azurerm_mssql_database.this.storage_account_type == "Zone"
    error_message = "Request zone redundancy for database and backups."
  }
}

run "SQL_STD_010_seven_day_floor" {
  command = plan
  assert {
    condition     = azurerm_mssql_database.this.short_term_retention_policy[0].retention_days == 7
    error_message = "Check the lower retention boundary."
  }
  assert {
    condition     = azurerm_mssql_database.this.storage_account_type == "Zone"
    error_message = "Keep recovery copies in this region."
  }
}

run "SQL_STD_010_longest_retention" {
  command = plan
  variables {
    backup_retention_days = 35
  }
  assert {
    condition     = azurerm_mssql_database.this.short_term_retention_policy[0].retention_days == 35
    error_message = "Check the upper retention boundary."
  }
}

run "SQL_STD_011_lock_server" {
  command = plan
  assert {
    condition     = azurerm_management_lock.this.scope == azurerm_mssql_server.this.id && azurerm_management_lock.this.lock_level == "CanNotDelete"
    error_message = "Set a deletion lock on the entire logical server."
  }
}

run "SQL_STD_012_cost_and_ownership" {
  command = plan
  assert {
    condition     = azurerm_mssql_server.this.tags == var.tags
    error_message = "Pass all four tags to azurerm_mssql_server.this."
  }
  assert {
    condition     = azurerm_mssql_database.this.tags == var.tags
    error_message = "Pass all four tags to azurerm_mssql_database.this."
  }
  assert {
    condition     = azurerm_private_endpoint.this.tags == var.tags
    error_message = "Pass all four tags to azurerm_private_endpoint.this."
  }
}

# Requirements added for traceability. Each run reads the planned resource.

run "SQL_STD_014_private_endpoint_and_proxy_policy" {
  command = plan
  assert {
    condition     = azurerm_private_endpoint.this.private_service_connection[0].private_connection_resource_id == azurerm_mssql_server.this.id && one(azurerm_private_endpoint.this.private_service_connection[0].subresource_names) == "sqlServer"
    error_message = "SQL-STD-014: a private endpoint must connect to the logical server."
  }
  assert {
    condition     = azurerm_private_endpoint.this.subnet_id == var.private_endpoint_subnet_id
    error_message = "SQL-STD-014: the private endpoint must use the subnet supplied."
  }
  assert {
    condition     = azurerm_mssql_server.this.connection_policy == "Proxy"
    error_message = "SQL-STD-014: the connection policy must be Proxy or Redirect, not Default."
  }
}

run "SQL_STD_015_private_dns_zone_group" {
  command = plan
  assert {
    condition     = length(azurerm_private_endpoint.this.private_dns_zone_group) == 1 && contains(azurerm_private_endpoint.this.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id)
    error_message = "SQL-STD-015: the private endpoint must register in the private DNS zone supplied."
  }
}

run "SQL_STD_018_database_diagnostic_setting" {
  command = plan
  assert {
    condition     = azurerm_monitor_diagnostic_setting.database.target_resource_id == azurerm_mssql_database.this.id && azurerm_monitor_diagnostic_setting.database.log_analytics_workspace_id == var.log_analytics_workspace_id
    error_message = "SQL-STD-018: the database needs a diagnostic setting that sends to the workspace supplied."
  }
  assert {
    condition     = toset([for log in azurerm_monitor_diagnostic_setting.database.enabled_log : log.category]) == toset(["Errors", "Deadlocks", "Timeouts"]) && one(azurerm_monitor_diagnostic_setting.database.enabled_metric).category == "Basic"
    error_message = "SQL-STD-018: send the Errors, Deadlocks and Timeouts logs and the Basic metrics."
  }
}

run "SQL_STD_025_zone_redundant_backup_storage" {
  command = plan
  assert {
    condition     = contains(["Zone", "GeoZone"], azurerm_mssql_database.this.storage_account_type)
    error_message = "SQL-STD-025: backup storage redundancy must be Zone or GeoZone."
  }
  assert {
    condition     = azurerm_mssql_database.this.zone_redundant
    error_message = "SQL-STD-025: the database must be zone redundant."
  }
}

run "SQL_STD_026_retention_and_redundancy_follow_targets" {
  command = plan
  variables {
    backup_retention_days = 21
  }
  assert {
    condition     = azurerm_mssql_database.this.short_term_retention_policy[0].retention_days == 21
    error_message = "SQL-STD-026: point-in-time retention must follow the recorded target."
  }
  assert {
    condition     = azurerm_mssql_database.this.storage_account_type == "Zone"
    error_message = "SQL-STD-026: backup storage redundancy must be set, not left at the default."
  }
}

run "SQL_STD_001_bad_server_name" {
  command = plan
  variables { server_name = "bad.server" }
  expect_failures = [var.server_name]
}

run "SQL_STD_001_wrong_resource" {
  command = plan
  variables { private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-test" }
  expect_failures = [var.private_endpoint_subnet_id]
}

run "SQL_STD_001_wrong_zone" {
  command = plan
  variables { private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net" }
  expect_failures = [var.private_dns_zone_id]
}

run "SQL_STD_003_bad_admin" {
  command = plan
  variables { entra_administrator = { login_username = "sql-admins", tenant_id = "00000000-0000-0000-0000-000000000000", object_id = "bad" } }
  expect_failures = [var.entra_administrator]
}

run "SQL_STD_006_wrong_workspace" {
  command = plan
  variables { log_analytics_workspace_id = "not-a-workspace" }
  expect_failures = [var.log_analytics_workspace_id]
}

run "SQL_STD_006_master_reserved" {
  command = plan
  variables { database_name = "MASTER" }
  expect_failures = [var.database_name]
}

run "SQL_STD_010_too_short" {
  command = plan
  variables { backup_retention_days = 6 }
  expect_failures = [var.backup_retention_days]
}

run "SQL_STD_010_too_long" {
  command = plan
  variables { backup_retention_days = 36 }
  expect_failures = [var.backup_retention_days]
}

run "SQL_STD_010_fraction" {
  command = plan
  variables { backup_retention_days = 7.5 }
  expect_failures = [var.backup_retention_days]
}

run "SQL_STD_012_missing_tag" {
  command = plan
  variables { tags = { owner = "example" } }
  expect_failures = [var.tags]
}
