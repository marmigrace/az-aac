resource "azurerm_batch_account" "this" {
  name                          = var.name
  resource_group_name           = var.resource_group_name
  location                      = var.location
  tags                          = var.tags
  pool_allocation_mode          = "BatchService"
  public_network_access_enabled = false
  allowed_authentication_modes  = ["AAD"]

  identity {
    type = "SystemAssigned"
  }
}
