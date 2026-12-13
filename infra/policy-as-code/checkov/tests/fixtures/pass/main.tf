resource "azurerm_container_registry" "example" {
  public_network_access_enabled = false
  admin_enabled                 = false
  anonymous_pull_enabled        = false
  tags = {
    cost_centre         = "shared"
    owner               = " team "
    environment         = "test"
    data_classification = "internal"
  }
}
