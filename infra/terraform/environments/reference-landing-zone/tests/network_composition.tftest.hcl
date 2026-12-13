# Every provider is mocked. IDs and addresses are synthetic. These tests do not authorise the forwarding policy or prove Azure traffic.
mock_provider "azapi" {}
mock_provider "azurerm" {}

override_data {
  target = data.azurerm_public_ip.inspection[0]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/publicIPAddresses/pip-firewall", "location" : "example-region", "sku" : "Standard", "allocation_method" : "Static" }
}

override_resource {
  target = module.hub.module.virtual_network.azapi_resource.vnet
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-hub" }
}

override_resource {
  target = module.hub.module.virtual_network.module.subnet["firewall"].azapi_resource.subnet[0]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-hub/subnets/AzureFirewallSubnet" }
}

override_resource {
  target = module.hub.module.virtual_network.module.subnet["endpoint"].azapi_resource.subnet[0]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-hub/subnets/snet-endpoint" }
}

override_resource {
  target = module.spoke["a"].module.virtual_network.azapi_resource.vnet
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-a" }
}

override_resource {
  target = module.spoke["a"].module.virtual_network.module.subnet["workload"].azapi_resource.subnet[0]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-a/subnets/snet-a" }
}

override_resource {
  target = module.spoke["b"].module.virtual_network.azapi_resource.vnet
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-b" }
}

override_resource {
  target = module.spoke["b"].module.virtual_network.module.subnet["workload"].azapi_resource.subnet[0]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-b/subnets/snet-b" }
}

override_resource {
  target = module.spoke["c"].module.virtual_network.azapi_resource.vnet
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-c" }
}

override_resource {
  target = module.inspection_nsg["source"].azurerm_network_security_group.this
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/networkSecurityGroups/nsg-source" }
}

override_resource {
  target = module.inspection_routes[0].azurerm_route_table.this["source"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/routeTables/rt-source" }
}

override_resource {
  target = module.inspection_nsg["destination"].azurerm_network_security_group.this
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/networkSecurityGroups/nsg-destination" }
}

override_resource {
  target = module.inspection_routes[0].azurerm_route_table.this["destination"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/routeTables/rt-destination" }
}

override_resource {
  target = module.inspection_policy[0].azurerm_firewall_policy.this
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/firewallPolicies/fwp-example" }
}

override_resource {
  target = module.inspection_firewall[0].azurerm_firewall.this
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/azureFirewalls/fw-example", "ip_configuration" : [{ "name" : "primary", "subnet_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-hub/subnets/AzureFirewallSubnet", "public_ip_address_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/publicIPAddresses/pip-firewall", "private_ip_address" : "192.0.2.4" }] }
}

override_resource {
  target = module.registry_dns[0].azurerm_private_dns_zone.this
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.azurecr.io" }
}

variables {
  subscription_id = "00000000-0000-0000-0000-000000000000"
  location        = "example-region"
  tags            = { "cost_centre" : "shared", "owner" : "example", "environment" : "test", "data_classification" : "internal" }
  hub             = { "name" : "vnet-hub", "resource_group_name" : "rg-example", "address_space" : ["192.0.2.0/24"], "subnets" : { "firewall" : { "name" : "AzureFirewallSubnet", "address_prefixes" : ["192.0.2.0/26"] }, "endpoint" : { "name" : "snet-endpoint", "address_prefixes" : ["192.0.2.64/26"], "network_security_group_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/networkSecurityGroups/nsg-endpoint" } } }
  spokes          = { "a" : { "name" : "vnet-a", "resource_group_name" : "rg-example", "address_space" : ["198.51.100.0/25"], "subnets" : { "workload" : { "name" : "snet-a", "address_prefixes" : ["198.51.100.0/26"] } } }, "b" : { "name" : "vnet-b", "resource_group_name" : "rg-example", "address_space" : ["203.0.113.0/24"], "subnets" : { "workload" : { "name" : "snet-b", "address_prefixes" : ["203.0.113.0/26"] } } }, "c" : { "name" : "vnet-c", "resource_group_name" : "rg-example", "address_space" : ["198.51.100.128/25"], "subnets" : {} } }
  inspection      = { "firewall_name" : "fw-example", "policy_name" : "fwp-example", "resource_group_name" : "rg-example", "public_ip_address_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/publicIPAddresses/pip-firewall", "firewall_subnet_key" : "firewall", "review_reference" : "synthetic-review-only", "source_workload" : { "spoke_key" : "a", "subnet_key" : "workload", "nsg_name" : "nsg-a", "route_table_name" : "rt-a" }, "destination_workload" : { "spoke_key" : "b", "subnet_key" : "workload", "nsg_name" : "nsg-b", "route_table_name" : "rt-b" }, "flows" : { "flow-001" : { "source_cidr" : "198.51.100.4/32", "destination_cidr" : "203.0.113.4/32", "protocol" : "TCP", "destination_port" : 443 } } }
}

run "NSI_STD_004_routes_bound_to_selected_subnets" {
  command = apply
  assert {
    condition     = output.spoke_subnet_settings.a.workload.route_table_id == output.inspection_route_table_ids.source && output.spoke_subnet_settings.b.workload.route_table_id == output.inspection_route_table_ids.destination && module.inspection_routes[0].routes.source.next_hop_in_ip_address == "192.0.2.4" && module.inspection_routes[0].routes.destination.next_hop_in_ip_address == "192.0.2.4"
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "NSI_STD_002_security_groups_bound" {
  command = apply
  assert {
    condition     = output.spoke_subnet_settings.a.workload.network_security_group_id == output.inspection_nsg_ids.source && output.spoke_subnet_settings.b.workload.network_security_group_id == output.inspection_nsg_ids.destination && length(module.inspection_nsg["source"].rule_priorities) == 3 && length(module.inspection_nsg["destination"].rule_priorities) == 3
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "HUB_STD_007_forwarding_scoped_to_inspected_spokes" {
  command = apply
  assert {
    condition     = azurerm_virtual_network_peering.hub_to_spoke["a"].allow_forwarded_traffic && azurerm_virtual_network_peering.spoke_to_hub["b"].allow_forwarded_traffic && !azurerm_virtual_network_peering.hub_to_spoke["c"].allow_forwarded_traffic && !azurerm_virtual_network_peering.spoke_to_hub["c"].allow_forwarded_traffic
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "PSC_STD_005_new_zone_endpoint_and_links" {
  command = apply
  variables {
    private_registry_connections = { "registry" : { "name" : "pe-registry", "resource_group_name" : "rg-example", "network_key" : "hub", "subnet_key" : "endpoint", "registry_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-service/providers/Microsoft.ContainerRegistry/registries/acrsynthetic", "client_spoke_keys" : ["a", "b"], "ownership_confirmed" : true } }
    private_registry_dns         = { "resource_group_name" : "rg-example", "ownership_confirmed" : true }
  }

  assert {
    condition     = module.private_registry_endpoint["registry"].connection.private_dns_zone_id == output.private_registry_dns_zone_id && module.private_registry_endpoint["registry"].connection.subnet_id == output.hub_subnet_ids.endpoint && module.private_registry_endpoint["registry"].connection.manual_request && toset(keys(module.registry_dns[0].virtual_network_link_ids)) == toset(["hub", "spoke-a", "spoke-b"])
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "PSC_STD_004_existing_zone_links" {
  command = apply
  variables {
    private_registry_connections = { "registry" : { "name" : "pe-registry", "resource_group_name" : "rg-example", "network_key" : "hub", "subnet_key" : "endpoint", "registry_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-service/providers/Microsoft.ContainerRegistry/registries/acrsynthetic", "client_spoke_keys" : ["a", "b"], "ownership_confirmed" : true } }
    private_registry_dns         = { "resource_group_name" : "rg-example", "ownership_confirmed" : true, "existing_zone_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.azurecr.io" }
  }

  assert {
    condition     = length(module.registry_dns) == 0 && toset(keys(azurerm_private_dns_zone_virtual_network_link.existing_registry)) == toset(["hub", "spoke-a", "spoke-b"]) && alltrue([for link in azurerm_private_dns_zone_virtual_network_link.existing_registry : !link.registration_enabled && link.resolution_policy == "Default"])
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "PSC_STD_006_endpoint_subnet_policies" {
  command = apply
  variables {
    private_registry_connections = { "registry" : { "name" : "pe-registry", "resource_group_name" : "rg-example", "network_key" : "hub", "subnet_key" : "endpoint", "registry_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-service/providers/Microsoft.ContainerRegistry/registries/acrsynthetic", "client_spoke_keys" : ["a", "b"], "ownership_confirmed" : true } }
    private_registry_dns         = { "resource_group_name" : "rg-example", "ownership_confirmed" : true }
  }

  assert {
    condition     = module.hub.subnet_settings.endpoint.private_endpoint_network_policies == "Enabled" && !module.hub.subnet_settings.endpoint.default_outbound_access_enabled
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "optional_paths_disabled_by_default" {
  command = plan
  variables {
    inspection = null
    spokes     = { "a" : { "name" : "vnet-a", "resource_group_name" : "rg-example", "address_space" : ["198.51.100.0/25"] }, "b" : { "name" : "vnet-b", "resource_group_name" : "rg-example", "address_space" : ["203.0.113.0/24"] }, "c" : { "name" : "vnet-c", "resource_group_name" : "rg-example", "address_space" : ["198.51.100.128/25"] } }
  }

  assert {
    condition     = length(output.inspection_firewall_ids) == 0 && length(output.inspection_route_table_ids) == 0 && length(output.private_registry_endpoint_ids) == 0 && output.private_registry_dns_zone_id == null && alltrue([for peer in azurerm_virtual_network_peering.hub_to_spoke : !peer.allow_forwarded_traffic])
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "reject_unscoped_forwarding" {
  command = plan
  variables {
    peering_allow_forwarded_traffic = true
  }

  expect_failures = [var.inspection]
}

run "reject_empty_flow_matrix" {
  command = plan
  variables {
    inspection = { "firewall_name" : "fw-example", "policy_name" : "fwp-example", "resource_group_name" : "rg-example", "public_ip_address_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/publicIPAddresses/pip-firewall", "firewall_subnet_key" : "firewall", "review_reference" : "synthetic-review-only", "source_workload" : { "spoke_key" : "a", "subnet_key" : "workload", "nsg_name" : "nsg-a", "route_table_name" : "rt-a" }, "destination_workload" : { "spoke_key" : "b", "subnet_key" : "workload", "nsg_name" : "nsg-b", "route_table_name" : "rt-b" }, "flows" : {} }
  }

  expect_failures = [var.inspection]
}

run "reject_invalid_flow_host" {
  command = plan
  variables {
    inspection = { "firewall_name" : "fw-example", "policy_name" : "fwp-example", "resource_group_name" : "rg-example", "public_ip_address_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/publicIPAddresses/pip-firewall", "firewall_subnet_key" : "firewall", "review_reference" : "synthetic-review-only", "source_workload" : { "spoke_key" : "a", "subnet_key" : "workload", "nsg_name" : "nsg-a", "route_table_name" : "rt-a" }, "destination_workload" : { "spoke_key" : "b", "subnet_key" : "workload", "nsg_name" : "nsg-b", "route_table_name" : "rt-b" }, "flows" : { "flow-001" : { "source_cidr" : "203.0.113.4/32", "destination_cidr" : "203.0.113.4/32", "protocol" : "TCP", "destination_port" : 443 } } }
  }

  expect_failures = [var.inspection]
}

run "reject_wildcard_flow" {
  command = plan
  variables {
    inspection = { "firewall_name" : "fw-example", "policy_name" : "fwp-example", "resource_group_name" : "rg-example", "public_ip_address_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/publicIPAddresses/pip-firewall", "firewall_subnet_key" : "firewall", "review_reference" : "synthetic-review-only", "source_workload" : { "spoke_key" : "a", "subnet_key" : "workload", "nsg_name" : "nsg-a", "route_table_name" : "rt-a" }, "destination_workload" : { "spoke_key" : "b", "subnet_key" : "workload", "nsg_name" : "nsg-b", "route_table_name" : "rt-b" }, "flows" : { "flow-001" : { "source_cidr" : "0.0.0.0/0", "destination_cidr" : "203.0.113.4/32", "protocol" : "TCP", "destination_port" : 443 } } }
  }

  expect_failures = [var.inspection]
}

run "reject_foreign_public_ip" {
  command = plan
  variables {
    inspection = { "firewall_name" : "fw-example", "policy_name" : "fwp-example", "resource_group_name" : "rg-example", "public_ip_address_id" : "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-example/providers/Microsoft.Network/publicIPAddresses/pip-firewall", "firewall_subnet_key" : "firewall", "review_reference" : "synthetic-review-only", "source_workload" : { "spoke_key" : "a", "subnet_key" : "workload", "nsg_name" : "nsg-a", "route_table_name" : "rt-a" }, "destination_workload" : { "spoke_key" : "b", "subnet_key" : "workload", "nsg_name" : "nsg-b", "route_table_name" : "rt-b" }, "flows" : { "flow-001" : { "source_cidr" : "198.51.100.4/32", "destination_cidr" : "203.0.113.4/32", "protocol" : "TCP", "destination_port" : 443 } } }
  }

  expect_failures = [var.inspection]
}

run "reject_missing_dns_ownership" {
  command = plan
  variables {
    private_registry_connections = { "registry" : { "name" : "pe-registry", "resource_group_name" : "rg-example", "network_key" : "hub", "subnet_key" : "endpoint", "registry_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-service/providers/Microsoft.ContainerRegistry/registries/acrsynthetic", "client_spoke_keys" : ["a", "b"], "ownership_confirmed" : true } }
  }

  expect_failures = [var.private_registry_connections]
}

run "reject_unreachable_spoke_client" {
  command = plan
  variables {
    private_registry_connections = { "registry" : { "name" : "pe-registry", "resource_group_name" : "rg-example", "network_key" : "a", "subnet_key" : "workload", "registry_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-service/providers/Microsoft.ContainerRegistry/registries/acrsynthetic", "client_spoke_keys" : ["b"], "ownership_confirmed" : true } }
    private_registry_dns         = { "resource_group_name" : "rg-example", "ownership_confirmed" : true }
  }

  expect_failures = [var.private_registry_connections]
}

run "reject_duplicate_registry_writer" {
  command = plan
  variables {
    private_registry_connections = { "registry" : { "name" : "pe-registry", "resource_group_name" : "rg-example", "network_key" : "hub", "subnet_key" : "endpoint", "registry_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-service/providers/Microsoft.ContainerRegistry/registries/acrsynthetic", "client_spoke_keys" : ["a", "b"], "ownership_confirmed" : true }, "duplicate" : { "name" : "pe-duplicate", "resource_group_name" : "rg-example", "network_key" : "hub", "subnet_key" : "endpoint", "registry_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-service/providers/Microsoft.ContainerRegistry/registries/acrsynthetic", "client_spoke_keys" : ["a", "b"], "ownership_confirmed" : true } }
    private_registry_dns         = { "resource_group_name" : "rg-example", "ownership_confirmed" : true }
  }

  expect_failures = [var.private_registry_connections]
}

