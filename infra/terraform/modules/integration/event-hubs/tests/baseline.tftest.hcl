# IDs are placeholders. Mock providers make no Azure calls.
mock_provider "azurerm" {}
mock_provider "azapi" {}

variables {
  name                = "evhns-example-test-example-region-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  sku                 = "Standard"
  capacity            = 1
  event_hubs = {
    evh-telemetry-test-example-region-001 = {
      partition_count        = 4
      message_retention_days = 3
      consumer_groups        = ["evhcg-analytics-test-example-region-001", "evhcg-archive-test-example-region-001"]
    }
  }
  private_endpoint_subnet_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.servicebus.windows.net"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "private_network_only" {
  command = plan
  assert {
    condition     = local.network_rulesets.public_network_access_enabled == false && local.network_rulesets.default_action == "Deny" && local.network_rulesets.trusted_service_access_enabled == false
    error_message = "Public access off, default deny and no trusted-services bypass."
  }
}

run "basic_rejected" {
  command = plan
  variables { sku = "Basic" }
  expect_failures = [var.sku]
}

run "missing_tag" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "capacity_above_standard_limit" {
  command = plan
  variables { capacity = 41 }
  expect_failures = [var.capacity]
}

run "premium_capacity_not_sold_rejected" {
  command = plan
  variables {
    sku      = "Premium"
    capacity = 3
  }
  expect_failures = [var.capacity]
}

run "standard_capacity_three_accepted" {
  command = plan
  variables { capacity = 3 }
  assert {
    condition     = output.name == var.name
    error_message = "Standard takes any whole number up to 40."
  }
}

run "partitions_above_standard_limit" {
  command = plan
  variables { event_hubs = { evh-telemetry-test-example-region-001 = { partition_count = 33, message_retention_days = 1 } } }
  expect_failures = [var.event_hubs]
}

run "retention_above_standard_limit" {
  command = plan
  variables { event_hubs = { evh-telemetry-test-example-region-001 = { partition_count = 1, message_retention_days = 8 } } }
  expect_failures = [var.event_hubs]
}

run "auto_inflate_on_premium_rejected" {
  command = plan
  variables {
    sku                      = "Premium"
    maximum_throughput_units = 4
  }
  expect_failures = [var.maximum_throughput_units]
}

run "default_consumer_group_rejected" {
  command = plan
  variables { event_hubs = { evh-telemetry-test-example-region-001 = { partition_count = 1, message_retention_days = 1, consumer_groups = ["$Default"] } } }
  expect_failures = [var.event_hubs]
}

run "read_only_lock_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

run "tagged_private_endpoint_with_dns" {
  command = plan
  assert {
    condition     = local.private_endpoints["namespace"].subnet_resource_id == var.private_endpoint_subnet_id && local.private_endpoints["namespace"].private_dns_zone_resource_ids[0] == var.private_dns_zone_id && local.private_endpoints["namespace"].tags["owner"] == "team"
    error_message = "The private endpoint uses the subnet, DNS zone and tags supplied."
  }
}

run "private_endpoint_name" {
  command = plan
  assert {
    condition     = local.private_endpoints["namespace"].name == "pep-${var.name}"
    error_message = "The private endpoint is named pep-<namespace name>."
  }
}

run "consumer_groups_created" {
  command = plan
  assert {
    condition     = length(azurerm_eventhub_consumer_group.this) == 2
    error_message = "One consumer group resource per listed group."
  }
}

run "premium_limits_accepted" {
  command = plan
  variables {
    sku        = "Premium"
    capacity   = 16
    event_hubs = { evh-telemetry-test-example-region-001 = { partition_count = 100, message_retention_days = 90 } }
  }
  assert {
    condition     = output.name == var.name
    error_message = "Premium limits must plan."
  }
}
