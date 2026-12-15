mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_mysql_flexible_server" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.DBforMySQL/flexibleServers/dataexample" }
  }
}

variables {
  name                = "dataexample"
  resource_group_name = "rg-example"
  location            = "example"
  tags                = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  delegated_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/private.mysql.database.azure.com"
  bootstrap_login     = "opsuser"
  bootstrap_password  = "Fixture-Only-123456!"
  password_revision   = 1
  retention_days      = 35
}

run "MYSQL_STD_001_delegated_access" {
  command = plan
  assert {
    condition     = azurerm_mysql_flexible_server.this.delegated_subnet_id == var.delegated_subnet_id && azurerm_mysql_flexible_server.this.private_dns_zone_id == var.private_dns_zone_id && azurerm_mysql_flexible_server.this.public_network_access == "Disabled"
    error_message = "Use only delegated subnet access with private DNS."
  }
}

run "MYSQL_STD_005_require_tls" {
  command = plan
  assert {
    condition     = azurerm_mysql_flexible_server_configuration.transport.server_name == azurerm_mysql_flexible_server.this.name && azurerm_mysql_flexible_server_configuration.transport.name == "require_secure_transport" && azurerm_mysql_flexible_server_configuration.transport.value == "ON"
    error_message = "Require encrypted database sessions."
  }
}

run "MYSQL_STD_006_redundant_standby" {
  command = plan
  assert {
    condition     = azurerm_mysql_flexible_server.this.high_availability[0].mode == "ZoneRedundant"
    error_message = "Request a standby in a different zone."
  }
}

run "MYSQL_STD_009_retention_window" {
  command = plan
  assert {
    condition     = azurerm_mysql_flexible_server.this.backup_retention_days == 35 && !azurerm_mysql_flexible_server.this.geo_redundant_backup_enabled
    error_message = "Honour the maximum selected retention in the chosen region."
  }
}

run "MYSQL_STD_015_delete_lock" {
  command = plan
  assert {
    condition     = azurerm_management_lock.protect.scope == azurerm_mysql_flexible_server.this.id && azurerm_management_lock.protect.lock_level == "CanNotDelete"
    error_message = "Protect the server from management deletion."
  }
}

run "initial_profile" {
  command = plan
  assert {
    condition     = azurerm_mysql_flexible_server.this.version == "8.4" && azurerm_mysql_flexible_server.this.sku_name == "GP_Standard_D2ds_v4" && azurerm_mysql_flexible_server.this.administrator_login == var.bootstrap_login && azurerm_mysql_flexible_server.this.administrator_password_wo_version == 1
    error_message = "Keep the chosen server tier, engine and bootstrap revision."
  }
}

run "MYSQL_STD_017_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_mysql_flexible_server.this.tags == var.tags
    error_message = "Tag all resources in scope with the agreed allocation and classification."
  }
}

run "refuse_duplicate_tag_key" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal", OWNER = "other" } }
  expect_failures = [var.tags]
}

run "refuse_short_retention" {
  command = plan
  variables { retention_days = 6 }
  expect_failures = [var.retention_days]
}

run "refuse_name" {
  command = plan
  variables { name = "invalid name" }
  expect_failures = [var.name]
}

run "refuse_tags" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = " " } }
  expect_failures = [var.tags]
}

run "refuse_delegated_subnet_id" {
  command = plan
  variables { delegated_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.delegated_subnet_id]
}

run "refuse_private_dns_zone_id" {
  command = plan
  variables { private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.private_dns_zone_id]
}

run "refuse_bootstrap_login" {
  command = plan
  variables { bootstrap_login = "invalid name" }
  expect_failures = [var.bootstrap_login]
}

run "refuse_bootstrap_password" {
  command = plan
  variables { bootstrap_password = "short" }
  expect_failures = [var.bootstrap_password]
}

run "refuse_password_revision" {
  command = plan
  variables { password_revision = 1000000 }
  expect_failures = [var.password_revision]
}

run "refuse_retention_days" {
  command = plan
  variables { retention_days = 36 }
  expect_failures = [var.retention_days]
}
