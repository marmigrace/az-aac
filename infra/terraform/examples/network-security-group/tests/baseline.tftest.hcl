mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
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

run "pass_inputs_to_module" {
  command = plan
  assert {
    condition     = output.name == var.name && output.rule_priorities["allow-web"] == 100 && output.rule_priorities["deny-peer-outbound"] == 4096
    error_message = "Propagate the supplied configuration through the child module."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}
