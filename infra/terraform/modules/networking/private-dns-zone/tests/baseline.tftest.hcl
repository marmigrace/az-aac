mock_provider "azurerm" {}

variables {
  name                = "privatelink.vaultcore.azure.net"
  resource_group_name = "rg-example-test"
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
    purpose             = "resolution"
  }
}

run "zone_only_by_default" {
  command = plan
  assert {
    condition = (
      azurerm_private_dns_zone.this.name == var.name &&
      azurerm_private_dns_zone.this.resource_group_name == var.resource_group_name &&
      output.name == var.name &&
      length(azurerm_private_dns_zone_virtual_network_link.this) == 0 &&
      length(output.virtual_network_link_ids) == 0
    )
    error_message = "The default plan must create the requested zone without linking any network."
  }
}

# The link is a prerequisite. Only a client query can prove PSC-STD-004.
run "PSC_STD_004_only_named_resolution_links" {
  command = plan
  variables {
    virtual_network_links = {
      network-a = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-a"
      network-b = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-b"
    }
  }
  assert {
    condition = length(azurerm_private_dns_zone_virtual_network_link.this) == 2 && (
      toset(keys(output.virtual_network_link_ids)) == toset(keys(var.virtual_network_links)) &&
      alltrue([for key, link in azurerm_private_dns_zone_virtual_network_link.this :
        link.name == key &&
        link.virtual_network_id == var.virtual_network_links[key] &&
        link.resource_group_name == var.resource_group_name &&
        link.private_dns_zone_name == var.name &&
        link.registration_enabled == false &&
        link.resolution_policy == "Default"
      ])
    )
    error_message = "Each chosen network needs exactly one resolution link to this zone with no registration or internet fallback."
  }
  assert {
    condition = (
      azurerm_private_dns_zone.this.tags == var.tags &&
      alltrue([for link in azurerm_private_dns_zone_virtual_network_link.this : link.tags == var.tags])
    )
    error_message = "GR-003 requires the supplied tags on both the zone and every link."
  }
}
