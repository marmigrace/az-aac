# SQL-STD-001, 003 and 004. A new logical server with no supplied SQL credentials.
resource "azurerm_mssql_server" "this" {
  name                          = var.server_name
  resource_group_name           = var.resource_group_name
  location                      = var.location
  version                       = "12.0"
  connection_policy             = "Proxy"
  minimum_tls_version           = "1.2"
  public_network_access_enabled = false

  # SQL-STD-007. The subscription owner must already provide Defender for SQL.
  express_vulnerability_assessment_enabled = true

  azuread_administrator {
    login_username              = var.entra_administrator.login_username
    object_id                   = var.entra_administrator.object_id
    tenant_id                   = var.entra_administrator.tenant_id
    azuread_authentication_only = true
  }

  tags = var.tags
}

# SQL-STD-006. Export server audit events through master, including new databases.
resource "azurerm_monitor_diagnostic_setting" "audit" {
  name                       = "diag-server-audit"
  target_resource_id         = "${azurerm_mssql_server.this.id}/databases/master"
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category = "SQLSecurityAuditEvents"
  }
}

resource "azurerm_mssql_server_extended_auditing_policy" "this" {
  server_id              = azurerm_mssql_server.this.id
  enabled                = true
  log_monitoring_enabled = true

  depends_on = [azurerm_monitor_diagnostic_setting.audit]
}

# SQL-STD-005, 009 and 010. Reject the region if this SKU cannot use zones.
resource "azurerm_mssql_database" "this" {
  name                                = var.database_name
  server_id                           = azurerm_mssql_server.this.id
  sku_name                            = "GP_Gen5_2"
  zone_redundant                      = true
  transparent_data_encryption_enabled = true
  storage_account_type                = "Zone"

  short_term_retention_policy {
    retention_days = var.backup_retention_days
  }

  tags = var.tags

  depends_on = [azurerm_mssql_server_extended_auditing_policy.this]
}

resource "azurerm_monitor_diagnostic_setting" "database" {
  name                       = "diag-database"
  target_resource_id         = azurerm_mssql_database.this.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  dynamic "enabled_log" {
    for_each = toset(["Errors", "Deadlocks", "Timeouts"])
    content {
      category = enabled_log.value
    }
  }

  enabled_metric {
    category = "Basic"
  }
}

# SQL-STD-011. Create last so approved teardown removes the lock first.
resource "azurerm_management_lock" "this" {
  name       = "lock-${var.server_name}"
  scope      = azurerm_mssql_server.this.id
  lock_level = "CanNotDelete"
  notes      = "Requires data owner approval before removal."

  depends_on = [azurerm_monitor_diagnostic_setting.database, azurerm_private_endpoint.this]
}
