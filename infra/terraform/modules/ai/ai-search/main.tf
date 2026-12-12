resource "azurerm_search_service" "this" {
  name                          = var.name
  location                      = var.location
  resource_group_name           = var.resource_group_name
  sku                           = "standard"
  replica_count                 = var.replicas
  partition_count               = var.partitions
  public_network_access_enabled = false
  local_authentication_enabled  = false
  network_rule_bypass_option    = "None"

  identity {
    type = "SystemAssigned"
  }

  tags = var.tags
}
