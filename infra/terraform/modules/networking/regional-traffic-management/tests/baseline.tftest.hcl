# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_lb" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/loadBalancers/lb-example" }
  }
  mock_resource "azurerm_lb_backend_address_pool" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/loadBalancers/lb-example/backendAddressPools/servers" }
  }
  mock_resource "azurerm_lb_probe" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/loadBalancers/lb-example/probes/tcp-443" }
  }
}
variables {
  name                = "regional-traffic-management-test"
  resource_group_name = "rg-example-test-001"
  location            = "examplelocation"
  tags                = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/clients"
}

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_lb.this.tags == var.tags
    error_message = "Apply the supplied tags to every resource that supports them."
  }
}

run "RT_STD_002_private_only" {
  command = plan

  assert {
    condition     = length(azurerm_lb.this.frontend_ip_configuration) == 1 && azurerm_lb.this.frontend_ip_configuration[0].subnet_id == var.subnet_id && azurerm_lb.this.frontend_ip_configuration[0].public_ip_address_id == null && azurerm_lb.this.frontend_ip_configuration[0].private_ip_address_allocation == "Dynamic" && azurerm_lb.this.frontend_ip_configuration[0].private_ip_address_version == "IPv4"
    error_message = "Keep a single internal IPv4 frontend."
  }
}

run "regional_zones" {
  command = plan

  assert {
    condition     = azurerm_lb.this.sku == "Standard" && azurerm_lb.this.sku_tier == "Regional" && toset(azurerm_lb.this.frontend_ip_configuration[0].zones) == toset(["1", "2", "3"])
    error_message = "Keep the three-zone regional profile."
  }
}

run "tcp_service_probe" {
  command = plan

  assert {
    condition     = azurerm_lb_probe.tcp.protocol == "Tcp" && azurerm_lb_probe.tcp.port == 443 && azurerm_lb_probe.tcp.interval_in_seconds == 10 && azurerm_lb_probe.tcp.number_of_probes == 2 && azurerm_lb_probe.tcp.loadbalancer_id == azurerm_lb.this.id
    error_message = "The probe must check the transport listener."
  }
}

run "listener_wiring" {
  command = plan

  assert {
    condition     = azurerm_lb_rule.tcp.protocol == "Tcp" && azurerm_lb_rule.tcp.frontend_port == 443 && azurerm_lb_rule.tcp.backend_port == 443 && azurerm_lb_rule.tcp.tcp_reset_enabled && !azurerm_lb_rule.tcp.floating_ip_enabled && azurerm_lb_rule.tcp.frontend_ip_configuration_name == "private" && azurerm_lb_rule.tcp.probe_id == azurerm_lb_probe.tcp.id && one(azurerm_lb_rule.tcp.backend_address_pool_ids) == azurerm_lb_backend_address_pool.servers.id && azurerm_lb_backend_address_pool.servers.loadbalancer_id == azurerm_lb.this.id
    error_message = "Check the listener, pool and probe belong together."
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

run "reject_parent_network" {
  command = plan
  variables { subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001" }
  expect_failures = [var.subnet_id]
}

run "reject_child_of_subnet" {
  command = plan
  variables { subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/front/child" }
  expect_failures = [var.subnet_id]
}

run "reject_public_address" {
  command = plan
  variables { subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a" }
  expect_failures = [var.subnet_id]
}
