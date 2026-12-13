# Only plan against the AzureRM mock. All identifiers and endpoints are synthetic.
mock_provider "azurerm" {
  override_during = plan
}

variables {
  name              = "vgw-example-test-001"
  location          = "example-region"
  gateway_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/GatewaySubnet"
  public_ip_ids = [
    "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/publicIPAddresses/pip-example-test-001",
    "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/publicIPAddresses/pip-example-test-002"
  ]
  resource_group_name = "rg-example-test-example-region-001"
  tags = {
    owner               = "platform"
    environment         = "test"
    cost_centre         = "shared"
    data_classification = "internal"
  }
}

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_virtual_network_gateway.this.tags == var.tags
    error_message = "Each taggable resource must receive every supplied tag."
  }
}

run "GR_003_missing_tag" {
  command = plan
  variables { tags = { owner = "platform" } }
  expect_failures = [var.tags]
}

run "GR_003_blank_tag" {
  command = plan
  variables { tags = { owner = "  ", environment = "test", data_classification = "internal", cost_centre = "shared" } }
  expect_failures = [var.tags]
}

run "GR_003_case_collision" {
  command = plan
  variables { tags = { owner = "platform", OWNER = "another", environment = "test", data_classification = "internal", cost_centre = "shared" } }
  expect_failures = [var.tags]
}

run "HYC_STD_008_both_instances" {
  command = plan

  assert {
    condition     = azurerm_virtual_network_gateway.this.active_active && length(azurerm_virtual_network_gateway.this.ip_configuration) == 2 && alltrue([for i, config in azurerm_virtual_network_gateway.this.ip_configuration : config.subnet_id == var.gateway_subnet_id && config.public_ip_address_id == var.public_ip_ids[i] && config.private_ip_address_allocation == "Dynamic"])
    error_message = "Both gateway interfaces must use the supplied public IPs and GatewaySubnet."
  }
}

run "HYC_STD_009_selected_size" {
  command = plan

  assert {
    condition     = azurerm_virtual_network_gateway.this.sku == "VpnGw2AZ" && azurerm_virtual_network_gateway.this.generation == "Generation2"
    error_message = "The candidate sizing must stay explicit. The plan cannot prove throughput."
  }
}

run "HYC_STD_001_no_dynamic_exchange" {
  command = plan

  assert {
    condition     = azurerm_virtual_network_gateway.this.type == "Vpn" && azurerm_virtual_network_gateway.this.vpn_type == "RouteBased" && !azurerm_virtual_network_gateway.this.bgp_enabled
    error_message = "Do not enable dynamic route exchange in a gateway-only deployment."
  }
}

run "HYC_STD_008_single_ip" {
  command = plan
  variables { public_ip_ids = ["/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/publicIPAddresses/pip-example-test-001"] }
  expect_failures = [var.public_ip_ids]
}

run "HYC_STD_008_duplicate_ip" {
  command = plan
  variables { public_ip_ids = ["/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/publicIPAddresses/pip-example-test-001", "/SUBSCRIPTIONS/00000000-0000-0000-0000-000000000000/RESOURCEGROUPS/RG-EXAMPLE-TEST-EXAMPLE-REGION-001/PROVIDERS/MICROSOFT.NETWORK/PUBLICIPADDRESSES/PIP-EXAMPLE-TEST-001"] }
  expect_failures = [var.public_ip_ids]
}

run "HYC_STD_008_wrong_subnet" {
  command = plan
  variables { gateway_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/snet-desktop" }
  expect_failures = [var.gateway_subnet_id]
}
