mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  location            = "australiaeast"
  next_hop_ip_address = "203.0.113.10"
  spokes = {
    source      = { name = "rt-source", resource_group_name = "rg-source", subnet_cidr = "192.0.2.0/24" }
    destination = { name = "rt-destination", resource_group_name = "rg-destination", subnet_cidr = "198.51.100.0/24" }
  }
  tags = { owner = "network", cost_centre = "example", environment = "test", data_classification = "internal" }
}

run "pass_inputs_to_module" {
  command = plan
  assert {
    condition     = output.routes.source.address_prefix == var.spokes.destination.subnet_cidr && output.routes.destination.next_hop_in_ip_address == var.next_hop_ip_address && length(output.route_table_ids) == 2
    error_message = "Propagate the supplied configuration through the child module."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}
