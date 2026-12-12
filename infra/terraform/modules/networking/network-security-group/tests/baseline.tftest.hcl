mock_provider "azurerm" {}

variables {
  name                = "nsg-workload-test"
  resource_group_name = "rg-example-test"
  location            = "australiaeast"
  subnet_cidr         = "192.0.2.0/24"
  peer_cidrs          = ["198.51.100.0/24", "203.0.113.0/24"]
  rules = [
    {
      name             = "allow-web"
      flow_id          = "flow-web"
      priority         = 100
      direction        = "Inbound"
      protocol         = "Tcp"
      local_cidr       = "192.0.2.10/32"
      peer_cidr        = "198.51.100.10/32"
      destination_port = 443
    },
    {
      name             = "allow-dns"
      flow_id          = "flow-dns"
      priority         = 4094
      direction        = "Outbound"
      protocol         = "Udp"
      local_cidr       = "192.0.2.20/32"
      peer_cidr        = "203.0.113.20/32"
      destination_port = 53
    }
  ]
  tags = { owner = "network", cost_centre = "example", environment = "test", data_classification = "internal" }
}

run "NSI_STD_002_directional_host_allows" {
  command = plan
  assert {
    condition = length(azurerm_network_security_group.this.security_rule) == 4 && alltrue([
      for rule in var.rules : length([for r in azurerm_network_security_group.this.security_rule : r if
        r.name == rule.name && r.description == rule.flow_id && r.access == "Allow" &&
        r.priority == rule.priority && r.direction == rule.direction && r.protocol == rule.protocol &&
        r.source_address_prefix == (rule.direction == "Inbound" ? rule.peer_cidr : rule.local_cidr) &&
        r.destination_address_prefix == (rule.direction == "Inbound" ? rule.local_cidr : rule.peer_cidr) &&
        r.source_port_range == "*" && r.destination_port_range == tostring(rule.destination_port)
      ]) == 1
    ])
    error_message = "Match each authorised initiation in the correct direction at the minimum and maximum allow priorities."
  }
  assert {
    condition     = azurerm_network_security_group.this.tags == var.tags && output.name == var.name && azurerm_network_security_group.this.resource_group_name == var.resource_group_name
    error_message = "Keep ownership tags, name and resource group."
  }
}

run "NSI_STD_003_peer_denials" {
  command = plan
  assert {
    condition = length([for r in azurerm_network_security_group.this.security_rule : r if
      r.access == "Deny" && r.protocol == "*" && r.source_port_range == "*" && r.destination_port_range == "*" &&
      ((r.direction == "Inbound" && r.priority == 4095 && r.destination_address_prefix == var.subnet_cidr && r.source_address_prefixes == toset(var.peer_cidrs)) ||
      (r.direction == "Outbound" && r.priority == 4096 && r.source_address_prefix == var.subnet_cidr && r.destination_address_prefixes == toset(var.peer_cidrs)))
    ]) == 2
    error_message = "Deny all other listed peer traffic both ways after approved rules and before Azure defaults."
  }
}

run "HUB_STD_004_deny_only_peers" {
  command = plan
  variables { rules = [] }
  assert {
    condition = length(azurerm_network_security_group.this.security_rule) == 2 && alltrue([for r in azurerm_network_security_group.this.security_rule :
      r.access == "Deny" && (r.direction == "Inbound" ? r.source_address_prefixes : r.destination_address_prefixes) == toset(var.peer_cidrs)
    ])
    error_message = "An empty approval list keeps only scoped denials, preserving local traffic."
  }
}

run "port_boundaries" {
  command = plan
  variables {
    rules = [merge(var.rules[0], { destination_port = 1 }), merge(var.rules[1], { destination_port = 65535 })]
  }
  assert {
    condition     = toset([for r in azurerm_network_security_group.this.security_rule : r.destination_port_range if r.access == "Allow"]) == toset(["1", "65535"])
    error_message = "Preserve the first and last permitted destination ports."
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

run "reject_missing_peers" {
  command = plan
  variables { peer_cidrs = [] }
  expect_failures = [var.peer_cidrs]
}

run "reject_overlapping_local" {
  command = plan
  variables { peer_cidrs = ["192.0.2.0/25"] }
  expect_failures = [var.peer_cidrs]
}

run "reject_duplicate_peer" {
  command = plan
  variables { peer_cidrs = ["198.51.100.0/24", "198.51.100.0/24"] }
  expect_failures = [var.peer_cidrs]
}

run "reject_duplicate_priority" {
  command = plan
  variables { rules = [var.rules[0], merge(var.rules[1], { priority = 100 })] }
  expect_failures = [var.rules]
}

run "reject_duplicate_name" {
  command = plan
  variables { rules = [var.rules[0], merge(var.rules[1], { name = "ALLOW-WEB" })] }
  expect_failures = [var.rules]
}

run "reject_peer_range" {
  command = plan
  variables { rules = [merge(var.rules[0], { peer_cidr = "198.51.100.0/24" })] }
  expect_failures = [var.rules]
}

run "reject_wildcard" {
  command = plan
  variables { rules = [merge(var.rules[0], { peer_cidr = "*" })] }
  expect_failures = [var.rules]
}

run "reject_local_outside" {
  command = plan
  variables { rules = [merge(var.rules[0], { local_cidr = "198.51.100.11/32" })] }
  expect_failures = [var.rules]
}

run "reject_peer_outside" {
  command = plan
  variables { rules = [merge(var.rules[0], { peer_cidr = "192.0.2.20/32" })] }
  expect_failures = [var.rules]
}

run "reject_port_zero" {
  command = plan
  variables { rules = [merge(var.rules[0], { destination_port = 0 })] }
  expect_failures = [var.rules]
}

run "reject_port_overflow" {
  command = plan
  variables { rules = [merge(var.rules[0], { destination_port = 65536 })] }
  expect_failures = [var.rules]
}

run "reject_fractional_port" {
  command = plan
  variables { rules = [merge(var.rules[0], { destination_port = 1.5 })] }
  expect_failures = [var.rules]
}

run "reject_reserved_priority" {
  command = plan
  variables { rules = [merge(var.rules[0], { priority = 4095 })] }
  expect_failures = [var.rules]
}

run "reject_low_priority" {
  command = plan
  variables { rules = [merge(var.rules[0], { priority = 99 })] }
  expect_failures = [var.rules]
}

run "reject_reserved_name" {
  command = plan
  variables { rules = [merge(var.rules[0], { name = "DENY-PEER-INBOUND" })] }
  expect_failures = [var.rules]
}

run "reject_missing_flow" {
  command = plan
  variables { rules = [merge(var.rules[0], { flow_id = "" })] }
  expect_failures = [var.rules]
}

run "reject_all_protocols" {
  command = plan
  variables { rules = [merge(var.rules[0], { protocol = "*" })] }
  expect_failures = [var.rules]
}

run "reject_direction" {
  command = plan
  variables { rules = [merge(var.rules[0], { direction = "Both" })] }
  expect_failures = [var.rules]
}
