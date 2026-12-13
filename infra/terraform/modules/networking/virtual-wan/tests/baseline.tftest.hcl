# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_virtual_wan" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualWans/virtual-wan-test" }
  }
}
variables {
  name                = "virtual-wan-test"
  resource_group_name = "rg-example-test-001"
  location            = "examplelocation"
  tags                = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  hub_name            = "hub-example"
  hub_prefix          = "198.18.0.0/23"
}

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_virtual_wan.this.tags == var.tags && azurerm_virtual_hub.this.tags == var.tags
    error_message = "Apply the supplied tags to every resource that supports them."
  }
}

run "VWAN_STD_001_standard_tier" {
  command = plan

  assert {
    condition     = azurerm_virtual_wan.this.type == "Standard" && azurerm_virtual_hub.this.sku == "Standard" && azurerm_virtual_hub.this.virtual_wan_id == azurerm_virtual_wan.this.id
    error_message = "Keep a Standard hub linked to its Standard WAN."
  }
}

run "isolated_transit" {
  command = plan

  assert {
    condition     = !azurerm_virtual_wan.this.allow_branch_to_branch_traffic && !azurerm_virtual_hub.this.branch_to_branch_traffic_enabled && !azurerm_virtual_wan.this.disable_vpn_encryption && azurerm_virtual_wan.this.office365_local_breakout_category == "None"
    error_message = "Do not enable branch transit, local breakout or cleartext VPN."
  }
}

run "hub_allocation" {
  command = plan

  assert {
    condition     = azurerm_virtual_hub.this.address_prefix == var.hub_prefix && azurerm_virtual_hub.this.virtual_router_auto_scale_min_capacity == 2 && azurerm_virtual_hub.this.location == azurerm_virtual_wan.this.location
    error_message = "Set the chosen range and base capacity in the approved region."
  }
}

run "reject_missing_tags" {
  command = plan
  variables { tags = { owner = "test" } }
  expect_failures = [var.tags]
}

run "reject_blank_owner" {
  command = plan
  variables { tags = { owner = " ", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_duplicate_tag_case" {
  command = plan
  variables { tags = { OWNER = "other", owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_invalid_name" {
  command = plan
  variables { name = "x" }
  expect_failures = [var.name]
}

run "reject_group_path" {
  command = plan
  variables { resource_group_name = "bad/group" }
  expect_failures = [var.resource_group_name]
}

run "reject_empty_location" {
  command = plan
  variables { location = " " }
  expect_failures = [var.location]
}

run "reject_misaligned" {
  command = plan
  variables { hub_prefix = "198.18.0.1/23" }
  expect_failures = [var.hub_prefix]
}

run "reject_smaller" {
  command = plan
  variables { hub_prefix = "198.18.0.0/24" }
  expect_failures = [var.hub_prefix]
}

run "reject_internet" {
  command = plan
  variables { hub_prefix = "8.8.8.0/23" }
  expect_failures = [var.hub_prefix]
}

run "reject_ipv6" {
  command = plan
  variables { hub_prefix = "2001:db8::/23" }
  expect_failures = [var.hub_prefix]
}

run "reject_mock_range_for_live_regions" {
  command = plan
  variables { location = "australiaeast" }
  expect_failures = [var.hub_prefix]
}
