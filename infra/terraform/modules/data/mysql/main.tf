resource "azurerm_mysql_flexible_server" "this" {
  name                              = var.name
  resource_group_name               = var.resource_group_name
  location                          = var.location
  tags                              = var.tags
  administrator_login               = var.bootstrap_login
  administrator_password_wo         = var.bootstrap_password
  administrator_password_wo_version = var.password_revision
  sku_name                          = "GP_Standard_D2ds_v4"
  version                           = "8.4"
  backup_retention_days             = var.retention_days
  geo_redundant_backup_enabled      = false
  delegated_subnet_id               = var.delegated_subnet_id
  private_dns_zone_id               = var.private_dns_zone_id
  public_network_access             = "Disabled"
  high_availability {
    mode = "ZoneRedundant"
  }
}

resource "azurerm_mysql_flexible_server_configuration" "transport" {
  name                = "require_secure_transport"
  resource_group_name = var.resource_group_name
  server_name         = azurerm_mysql_flexible_server.this.name
  value               = "ON"
}

resource "azurerm_management_lock" "protect" {
  name       = "lock-${var.name}"
  scope      = azurerm_mysql_flexible_server.this.id
  lock_level = "CanNotDelete"
  depends_on = [azurerm_mysql_flexible_server_configuration.transport]
}
