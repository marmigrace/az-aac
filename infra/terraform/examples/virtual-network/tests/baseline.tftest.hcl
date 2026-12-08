mock_provider "azurerm" {}

variables {
  subscription_id     = "mock-subscription"
  name                = "example-vnet"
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

run "module_wiring" {
  command = plan
  assert {
    condition = (
      output.name == var.name &&
      output.resource_group_name == var.resource_group_name &&
      output.location == var.location &&
      tolist(output.address_space) == var.address_space
    )
    error_message = "Root must pass through VNet inputs and outputs."
  }
}

