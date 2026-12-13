resource "azurerm_database_migration_service" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.subnet_id
  sku_name            = "Premium_4vCores"
}
