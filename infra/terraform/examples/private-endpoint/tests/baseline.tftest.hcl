mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "pep-example-test"
  resource_group_name = "rg-example-test"
  location            = "australiaeast"
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  target = {
    service     = "container-registry"
    resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.ContainerRegistry/registries/crexampletest001"
  }
  private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/privateDnsZones/privatelink.azurecr.io"
  ownership_confirmed = true
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
    purpose             = "registry"
  }
}

run "requested_connection" {
  command = plan
  assert {
    condition = output.connection.name == var.name && (
      output.connection.subnet_id == var.subnet_id &&
      output.connection.target_id == var.target.resource_id &&
      output.connection.subresource == "registry" &&
      output.connection.manual_request &&
      output.connection.private_dns_zone_id == var.private_dns_zone_id
    )
    error_message = "The planned connection must bind the supplied subnet, registry and zone and request approval."
  }
}

run "reject_wrong_endpoint_subscription" {
  command = plan
  variables {
    subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  }
  expect_failures = [var.subnet_id]
}
