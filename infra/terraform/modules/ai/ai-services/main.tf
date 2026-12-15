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

  # Leave bypass unset. The provider accepts it only for kind OpenAI, AIServices or TextAnalytics, and this module uses FormRecognizer.
  network_acls {
    default_action = "Deny"
  }

  identity {
    type = "SystemAssigned"
  }
}
