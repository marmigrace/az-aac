resource "azurerm_virtual_wan" "this" {
  name                              = var.name
  resource_group_name               = var.resource_group_name
  location                          = var.location
  type                              = "Standard"
  allow_branch_to_branch_traffic    = false
  disable_vpn_encryption            = false
  office365_local_breakout_category = "None"
  tags                              = var.tags
}

resource "azurerm_virtual_hub" "this" {
  name                                   = var.hub_name
  location                               = var.location
  resource_group_name                    = var.resource_group_name
  virtual_wan_id                         = azurerm_virtual_wan.this.id
  sku                                    = "Standard"
  address_prefix                         = var.hub_prefix
  branch_to_branch_traffic_enabled       = false
  virtual_router_auto_scale_min_capacity = 2
  tags                                   = var.tags
}
