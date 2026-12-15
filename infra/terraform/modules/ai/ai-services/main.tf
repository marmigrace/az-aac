resource "azurerm_cognitive_account" "this" {
  name                               = var.name
  resource_group_name                = var.resource_group_name
  location                           = var.location
  tags                               = var.tags
  kind                               = "FormRecognizer"
  sku_name                           = "S0"
  custom_subdomain_name              = var.name
  local_auth_enabled                 = false
  public_network_access_enabled      = false
  outbound_network_access_restricted = true

  network_acls {
    default_action = "Deny"
    bypass         = "None"
  }

  identity {
    type = "SystemAssigned"
  }
}
