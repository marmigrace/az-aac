resource "azurerm_app_configuration" "this" {
  name                                             = var.name
  resource_group_name                              = var.resource_group_name
  location                                         = var.location
  tags                                             = var.tags
  sku                                              = "standard"
  public_network_access                            = "Disabled"
  local_auth_enabled                               = false
  data_plane_proxy_authentication_mode             = "Pass-through"
  data_plane_proxy_private_link_delegation_enabled = false
  purge_protection_enabled                         = true
  soft_delete_retention_days                       = var.retention_days
}
