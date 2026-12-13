# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_nat_gateway" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/natGateways/nat-gateway-test" }
  }
  mock_resource "azurerm_public_ip" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a" }
  }
}
variables {
  name                 = "nat-gateway-test"
  resource_group_name  = "rg-example-test-001"
  location             = "examplelocation"
  tags                 = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  public_ip_name       = "pip-example-a"
  idle_timeout_minutes = 4
}

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_nat_gateway.this.tags == var.tags && azurerm_public_ip.egress.tags == var.tags
    error_message = "Apply the supplied tags to every resource that supports them."
  }
}

run "NAT_STD_004_matching_static_address" {
  command = plan

  assert {
    condition     = azurerm_public_ip.egress.sku == azurerm_nat_gateway.this.sku_name && azurerm_public_ip.egress.allocation_method == "Static" && azurerm_public_ip.egress.ip_version == "IPv4" && azurerm_public_ip.egress.location == azurerm_nat_gateway.this.location && azurerm_nat_gateway_public_ip_association.egress.public_ip_address_id == azurerm_public_ip.egress.id && azurerm_nat_gateway_public_ip_association.egress.nat_gateway_id == azurerm_nat_gateway.this.id
    error_message = "Attach only the matching static StandardV2 address."
  }
}

run "NAT_STD_007_gateway_tier" {
  command = plan

  assert {
    condition     = azurerm_nat_gateway.this.sku_name == "StandardV2" && try(length(azurerm_nat_gateway.this.zones), 0) == 0 && try(length(azurerm_public_ip.egress.zones), 0) == 0
    error_message = "Use the StandardV2 profile without explicit zones."
  }
}

run "minimum_timeout" {
  command = plan

  assert {
    condition     = azurerm_nat_gateway.this.idle_timeout_in_minutes == 4
    error_message = "Use the requested four-minute timeout."
  }
}

run "maximum_timeout" {
  command = plan
  variables { idle_timeout_minutes = 120 }
  assert {
    condition     = azurerm_nat_gateway.this.idle_timeout_in_minutes == 120
    error_message = "Accept the upper timeout boundary."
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

run "reject_short_timeout" {
  command = plan
  variables { idle_timeout_minutes = 3 }
  expect_failures = [var.idle_timeout_minutes]
}

run "reject_long_timeout" {
  command = plan
  variables { idle_timeout_minutes = 121 }
  expect_failures = [var.idle_timeout_minutes]
}

run "reject_fraction" {
  command = plan
  variables { idle_timeout_minutes = 9.2 }
  expect_failures = [var.idle_timeout_minutes]
}

run "reject_invalid_address_name" {
  command = plan
  variables { public_ip_name = "bad/id" }
  expect_failures = [var.public_ip_name]
}
