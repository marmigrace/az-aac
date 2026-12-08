resource "azurerm_container_registry" "example" {
  public_network_access_enabled = true
  admin_enabled                 = true
  tags = {
    cost_centre = "shared"
    owner       = ""
  }
}
