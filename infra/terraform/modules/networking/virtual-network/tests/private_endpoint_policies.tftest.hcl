# IDs are placeholders. The mock provider makes no Azure calls.
#
# A run named for a requirement (VNET_STD_002_...) proves it. It reads the
# planned virtual network or subnets from the Azure Verified Module outputs, or,
# for an input rule, expects the input to be rejected.
mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001"
    }
  }
}

variables {
  name          = "vnet-example-test-example-region-001"
  parent_id     = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001"
  location      = "example-region"
  address_space = ["192.0.2.0/25", "192.0.2.128/25"]
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "PSC_STD_006_private_endpoint_policies_enabled" {
  command = plan
  variables {
    subnets = { "app" : { "name" : "snet-app", "address_prefixes" : ["192.0.2.0/27"], "network_security_group_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/networkSecurityGroups/nsg-app" } }
  }

  assert {
    condition     = module.virtual_network.subnets["app"].resource.body.properties.privateEndpointNetworkPolicies == "Enabled"
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

