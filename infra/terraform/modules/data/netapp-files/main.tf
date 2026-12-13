resource "azurerm_netapp_account" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags

}

resource "azurerm_netapp_pool" "capacity" {
  name                = var.pool_name
  account_name        = azurerm_netapp_account.this.name
  location            = var.location
  resource_group_name = var.resource_group_name
  service_level       = "Premium"
  size_in_tb          = var.pool_size_tib
  qos_type            = "Auto"
  encryption_type     = "Single"
  tags                = var.tags
}
