mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.Network/virtualNetworks/example-vnet"
    }
  }
}

mock_provider "azurerm" {
  mock_resource "azurerm_network_security_group" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.Network/networkSecurityGroups/example-vnet-nsg"
    }
  }
}

variables {
  subscription_id     = "mock-subscription"
  name                = "example-vnet"
  resource_group_name = "example"
  location            = "example-region"
  address_space       = ["192.0.2.0/24"]
  subnets = {
    app     = { name = "app", address_prefixes = ["192.0.2.0/27"] }
    gateway = { name = "GatewaySubnet", address_prefixes = ["192.0.2.32/27"] }
  }
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "module_wiring" {
  command = apply
  assert {
    condition = (
      output.name == var.name &&
      output.parent_id == "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group_name}" &&
      length(output.subnet_ids) == 2 &&
      azurerm_network_security_group.this.name == "${var.name}-nsg" &&
      azurerm_network_security_group.this.tags == var.tags
    )
    error_message = "Root must build the parent ID, one NSG and the subnets."
  }
}
