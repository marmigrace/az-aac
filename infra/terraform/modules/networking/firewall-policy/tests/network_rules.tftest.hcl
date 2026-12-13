mock_provider "azurerm" {}

variables {
  name                = "fwp-example"
  resource_group_name = "rg-example"
  location            = "example-region"
  tags                = { "cost_centre" : "shared", "owner" : "example", "environment" : "test", "data_classification" : "internal" }
}

run "NSI_STD_001_explicit_network_matrix" {
  command = plan
  variables {
    network_rules = { "flow-001" : { "source_cidr" : "198.51.100.4/32", "destination_cidr" : "203.0.113.4/32", "protocol" : "TCP", "destination_port" : 443 } }
  }

  assert {
    condition     = one(azurerm_firewall_policy_rule_collection_group.network[0].network_rule_collection).action == "Allow" && one(one(one(azurerm_firewall_policy_rule_collection_group.network[0].network_rule_collection).rule).source_addresses) == "198.51.100.4/32" && one(one(one(azurerm_firewall_policy_rule_collection_group.network[0].network_rule_collection).rule).destination_addresses) == "203.0.113.4/32" && one(one(one(azurerm_firewall_policy_rule_collection_group.network[0].network_rule_collection).rule).destination_ports) == "443"
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "no_application_grants_by_default" {
  command = plan
  assert {
    condition     = length(azurerm_firewall_policy_rule_collection_group.network) == 0
    error_message = "The integrated path must preserve the reviewed bindings and scope."
  }
}

run "reject_wildcard" {
  command = plan
  variables { network_rules = { "flow-001" : { "source_cidr" : "0.0.0.0/0", "destination_cidr" : "203.0.113.4/32", "protocol" : "TCP", "destination_port" : 443 } } }
  expect_failures = [var.network_rules]
}

run "reject_public_host" {
  command = plan
  variables { network_rules = { "flow-001" : { "source_cidr" : "8.8.8.8/32", "destination_cidr" : "203.0.113.4/32", "protocol" : "TCP", "destination_port" : 443 } } }
  expect_failures = [var.network_rules]
}

run "reject_wildcard_protocol" {
  command = plan
  variables { network_rules = { "flow-001" : { "source_cidr" : "198.51.100.4/32", "destination_cidr" : "203.0.113.4/32", "protocol" : "Any", "destination_port" : 443 } } }
  expect_failures = [var.network_rules]
}

run "reject_bad_port" {
  command = plan
  variables { network_rules = { "flow-001" : { "source_cidr" : "198.51.100.4/32", "destination_cidr" : "203.0.113.4/32", "protocol" : "TCP", "destination_port" : 0 } } }
  expect_failures = [var.network_rules]
}

