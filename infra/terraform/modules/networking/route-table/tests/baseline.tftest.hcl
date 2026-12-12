mock_provider "azurerm" {}

variables {
  location            = "australiaeast"
  next_hop_ip_address = "203.0.113.10"
  spokes = {
    source      = { name = "rt-source", resource_group_name = "rg-source", subnet_cidr = "192.0.2.0/24" }
    destination = { name = "rt-destination", resource_group_name = "rg-destination", subnet_cidr = "198.51.100.0/24" }
  }
  tags = { owner = "network", cost_centre = "example", environment = "test", data_classification = "internal" }
}

run "NSI_STD_004_inspection_next_hop" {
  command = plan
  assert {
    condition = length(azurerm_route_table.this) == 2 && alltrue([for side, t in azurerm_route_table.this :
      t.name == var.spokes[side].name && t.resource_group_name == var.spokes[side].resource_group_name &&
      t.tags == var.tags && !t.bgp_route_propagation_enabled && length(t.route) == 1 &&
      one(t.route).next_hop_type == "VirtualAppliance" && one(t.route).next_hop_in_ip_address == var.next_hop_ip_address
    ])
    error_message = "Each owner group must get one table with one route to the nominated appliance and no gateway route propagation."
  }
}

run "NSI_STD_005_same_return_appliance" {
  command = plan
  assert {
    condition     = one(azurerm_route_table.this["destination"].route).next_hop_in_ip_address == one(azurerm_route_table.this["source"].route).next_hop_in_ip_address && output.routes.destination.next_hop_in_ip_address == var.next_hop_ip_address
    error_message = "Both directions must nominate the same inspection appliance."
  }
}

run "HUB_STD_005_opposite_prefixes" {
  command = plan
  assert {
    condition     = one(azurerm_route_table.this["source"].route).address_prefix == var.spokes.destination.subnet_cidr && one(azurerm_route_table.this["destination"].route).address_prefix == var.spokes.source.subnet_cidr
    error_message = "The source route targets the destination and the return route targets the source."
  }
}

run "adjacent_small_subnets" {
  command = plan
  variables {
    spokes = {
      source      = merge(var.spokes.source, { subnet_cidr = "192.0.2.0/29" })
      destination = merge(var.spokes.destination, { subnet_cidr = "192.0.2.8/29" })
    }
  }
  assert {
    condition     = output.routes.source.address_prefix == "192.0.2.8/29" && output.routes.destination.address_prefix == "192.0.2.0/29"
    error_message = "Adjacent /29 networks are distinct."
  }
}

run "reject_blank_location" {
  command = plan
  variables { location = "  " }
  expect_failures = [var.location]
}

run "reject_blank_owner" {
  command = plan
  variables { tags = merge(var.tags, { owner = " " }) }
  expect_failures = [var.tags]
}

run "reject_missing_return" {
  command = plan
  variables { spokes = { source = var.spokes.source } }
  expect_failures = [var.spokes]
}

run "reject_duplicate_name" {
  command = plan
  variables { spokes = merge(var.spokes, { destination = merge(var.spokes.destination, { name = "RT-SOURCE" }) }) }
  expect_failures = [var.spokes]
}

run "reject_duplicate_prefix" {
  command = plan
  variables { spokes = merge(var.spokes, { destination = merge(var.spokes.destination, { subnet_cidr = "192.0.2.0/24" }) }) }
  expect_failures = [var.spokes]
}

run "reject_overlap" {
  command = plan
  variables { spokes = merge(var.spokes, { destination = merge(var.spokes.destination, { subnet_cidr = "192.0.2.128/25" }) }) }
  expect_failures = [var.spokes]
}

run "reject_host_bits" {
  command = plan
  variables { spokes = merge(var.spokes, { destination = merge(var.spokes.destination, { subnet_cidr = "198.51.100.1/24" }) }) }
  expect_failures = [var.spokes]
}

run "reject_default_route" {
  command = plan
  variables { spokes = merge(var.spokes, { destination = merge(var.spokes.destination, { subnet_cidr = "0.0.0.0/0" }) }) }
  expect_failures = [var.spokes]
}

run "reject_tiny_subnet" {
  command = plan
  variables { spokes = merge(var.spokes, { destination = merge(var.spokes.destination, { subnet_cidr = "198.51.100.0/30" }) }) }
  expect_failures = [var.spokes]
}

run "reject_source_hop" {
  command = plan
  variables { next_hop_ip_address = "192.0.2.9" }
  expect_failures = [var.next_hop_ip_address]
}

run "reject_destination_hop" {
  command = plan
  variables { next_hop_ip_address = "198.51.100.9" }
  expect_failures = [var.next_hop_ip_address]
}

run "reject_malformed" {
  command = plan
  variables { next_hop_ip_address = "203.0.113.256" }
  expect_failures = [var.next_hop_ip_address]
}

run "reject_unspecified_address" {
  command = plan
  variables { next_hop_ip_address = "0.0.0.0" }
  expect_failures = [var.next_hop_ip_address]
}

run "reject_empty" {
  command = plan
  variables { next_hop_ip_address = "" }
  expect_failures = [var.next_hop_ip_address]
}
