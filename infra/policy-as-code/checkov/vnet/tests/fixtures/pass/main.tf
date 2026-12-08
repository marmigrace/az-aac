resource "azurerm_virtual_network" "example" {
  name                = "example"
  resource_group_name = "example"
  location            = "example-region"
  address_space       = ["192.0.2.0/24"]
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}
