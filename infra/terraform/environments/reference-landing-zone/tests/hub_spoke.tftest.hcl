# Mock providers make no Azure call. Names, IDs and ranges are placeholders
# (192.0.2.0/24, 198.51.100.0/24 and 203.0.113.0/24 are documentation ranges).
#
# A mock proves what the root sets in the plan. It does not prove what Azure does.
# No Azure test has been run for this root.
mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001"
    }
  }
}

mock_provider "azurerm" {}

variables {
  subscription_id = "00000000-0000-0000-0000-000000000000"
  location        = "example-region"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
  hub = {
    name                = "vnet-hub-test-example-region-001"
    resource_group_name = "rg-hub-test-example-region-001"
    address_space       = ["192.0.2.0/24"]
  }
  spokes = {
    a = {
      name                = "vnet-spoke-a-test-example-region-001"
      resource_group_name = "rg-spoke-a-test-example-region-001"
      address_space       = ["198.51.100.0/24"]
    }
    b = {
      name                = "vnet-spoke-b-test-example-region-001"
      resource_group_name = "rg-spoke-b-test-example-region-001"
      address_space       = ["203.0.113.0/24"]
    }
  }
}

run "HUB_STD_002_peering_both_directions" {
  command = plan
  assert {
    condition = (
      length(azurerm_virtual_network_peering.hub_to_spoke) == 2 &&
      length(azurerm_virtual_network_peering.spoke_to_hub) == 2 &&
      alltrue([for p in azurerm_virtual_network_peering.hub_to_spoke : p.allow_virtual_network_access]) &&
      alltrue([for p in azurerm_virtual_network_peering.spoke_to_hub : p.allow_virtual_network_access])
    )
    error_message = "HUB-STD-002: each spoke needs a peering in both directions with virtual network access allowed."
  }
}

run "HUB_STD_007_forwarded_traffic_off_by_default" {
  command = plan
  assert {
    condition = (
      alltrue([for p in azurerm_virtual_network_peering.hub_to_spoke : p.allow_forwarded_traffic == false]) &&
      alltrue([for p in azurerm_virtual_network_peering.spoke_to_hub : p.allow_forwarded_traffic == false])
    )
    error_message = "HUB-STD-007: forwarded traffic must be off on both directions by default."
  }
}

run "HUB_STD_007_forwarded_traffic_on_when_requested" {
  command = plan
  variables {
    peering_allow_forwarded_traffic = true
  }
  assert {
    condition = (
      alltrue([for p in azurerm_virtual_network_peering.hub_to_spoke : p.allow_forwarded_traffic]) &&
      alltrue([for p in azurerm_virtual_network_peering.spoke_to_hub : p.allow_forwarded_traffic])
    )
    error_message = "HUB-STD-007: the input must turn forwarded traffic on in both directions."
  }
}

run "HUB_STD_008_gateway_transit_off_by_default" {
  command = plan
  assert {
    condition = (
      alltrue([for p in azurerm_virtual_network_peering.hub_to_spoke : p.allow_gateway_transit == false && p.use_remote_gateways == false]) &&
      alltrue([for p in azurerm_virtual_network_peering.spoke_to_hub : p.allow_gateway_transit == false && p.use_remote_gateways == false])
    )
    error_message = "HUB-STD-008: gateway transit and remote gateways must be off by default."
  }
}

run "HUB_STD_008_gateway_transit_on_when_requested" {
  command = plan
  variables {
    peering_allow_gateway_transit = true
    peering_use_remote_gateways   = true
  }
  assert {
    condition = (
      alltrue([for p in azurerm_virtual_network_peering.hub_to_spoke : p.allow_gateway_transit && p.use_remote_gateways == false]) &&
      alltrue([for p in azurerm_virtual_network_peering.spoke_to_hub : p.use_remote_gateways && p.allow_gateway_transit == false])
    )
    error_message = "HUB-STD-008: transit applies to the hub side only and remote gateways to the spoke side only."
  }
}

run "HUB_STD_001_overlapping_spoke_ranges_rejected" {
  command = plan
  variables {
    spokes = {
      a = {
        name                = "vnet-spoke-a-test-example-region-001"
        resource_group_name = "rg-spoke-a-test-example-region-001"
        address_space       = ["198.51.100.0/24"]
      }
      b = {
        name                = "vnet-spoke-b-test-example-region-001"
        resource_group_name = "rg-spoke-b-test-example-region-001"
        address_space       = ["198.51.100.128/25"]
      }
    }
  }
  expect_failures = [var.spokes]
}

run "HUB_STD_001_spoke_overlapping_hub_rejected" {
  command = plan
  variables {
    hub = {
      name                = "vnet-hub-test-example-region-001"
      resource_group_name = "rg-hub-test-example-region-001"
      address_space       = ["198.51.100.0/23"]
    }
  }
  expect_failures = [var.spokes]
}

run "HUB_STD_001_empty_hub_range_rejected" {
  command = plan
  variables {
    hub = {
      name                = "vnet-hub-test-example-region-001"
      resource_group_name = "rg-hub-test-example-region-001"
      address_space       = []
    }
  }
  expect_failures = [var.hub]
}

run "no_spokes_rejected" {
  command = plan
  variables {
    spokes = {}
  }
  expect_failures = [var.spokes]
}

run "HUB_STD_001_empty_spoke_range_rejected" {
  command = plan
  variables {
    spokes = {
      a = {
        name                = "vnet-spoke-a-test-example-region-001"
        resource_group_name = "rg-spoke-a-test-example-region-001"
        address_space       = []
      }
    }
  }
  expect_failures = [var.spokes]
}

run "outputs_one_peering_pair_per_spoke" {
  command = apply
  assert {
    condition = (
      length(output.spoke_ids) == 2 &&
      length(output.hub_to_spoke_peering_ids) == 2 &&
      length(output.spoke_to_hub_peering_ids) == 2 &&
      output.hub_id != ""
    )
    error_message = "The root must output the hub ID, each spoke ID and both peering IDs for each spoke."
  }
}
