mock_provider "azurerm" {}

variables {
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

run "PSC_STD_001_registry_only" {
  command = plan
  assert {
    condition = azurerm_private_endpoint.this.name == var.name && (
      azurerm_private_endpoint.this.location == var.location &&
      azurerm_private_endpoint.this.resource_group_name == var.resource_group_name &&
      azurerm_private_endpoint.this.subnet_id == var.subnet_id &&
      length(azurerm_private_endpoint.this.private_service_connection) == 1 &&
      azurerm_private_endpoint.this.private_service_connection[0].private_connection_resource_id == var.target.resource_id &&
      one(azurerm_private_endpoint.this.private_service_connection[0].subresource_names) == "registry"
    )
    error_message = "Plan exactly one connection to the requested ACR registry on the specified subnet."
  }
  assert {
    condition     = azurerm_private_endpoint.this.tags == var.tags
    error_message = "The endpoint needs every supplied tag."
  }
}

run "PSC_STD_002_manual_request" {
  command = plan
  assert {
    condition = azurerm_private_endpoint.this.private_service_connection[0].is_manual_connection && (
      azurerm_private_endpoint.this.private_service_connection[0].name == var.name &&
      length(trimspace(azurerm_private_endpoint.this.private_service_connection[0].request_message)) > 0
    )
    error_message = "Request manual approval with a nonblank message. Check the owner's decision separately."
  }
}

run "PSC_STD_005_one_zone_group" {
  command = plan
  assert {
    condition = length(azurerm_private_endpoint.this.private_dns_zone_group) == 1 && (
      azurerm_private_endpoint.this.private_dns_zone_group[0].name == "default" &&
      one(azurerm_private_endpoint.this.private_dns_zone_group[0].private_dns_zone_ids) == var.private_dns_zone_id
    )
    error_message = "Use only the supplied registry zone for the endpoint's DNS group."
  }
}

run "short_registry_name_in_separate_group" {
  command = plan
  variables {
    target = {
      service     = "container-registry"
      resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-registry-test/providers/Microsoft.ContainerRegistry/registries/acr01"
    }
  }
  assert {
    condition     = azurerm_private_endpoint.this.private_service_connection[0].private_connection_resource_id == var.target.resource_id
    error_message = "Keep the target's resource group and five-character registry name."
  }
}
