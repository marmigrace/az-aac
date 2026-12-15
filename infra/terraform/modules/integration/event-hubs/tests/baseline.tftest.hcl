# IDs are placeholders. Mock providers make no Azure calls.
#
# Runs that prove a requirement use command = apply against mock providers, so
# the planned values of the namespace and its private endpoint are readable
# through the Azure Verified Module outputs. With command = plan those values
# are unknown. Nothing is created in Azure.
#
# The lock (EH-STD-009) cannot be read: the Azure Verified Module does not
# output it, so no run here is named EH_STD_009 and none proves the lock. The
# lock_* runs below check only the input. EH-STD-009 is proved outside this
# file: infra/policy-as-code/opa/tests/test_event_hubs_lock_plan.py runs the OPA
# control on a plan shaped like this module's, with and without the lock, and
# infra/policy-as-code/opa/event-hubs/EH_STD_009_test.rego holds the unit tests.
mock_provider "azurerm" {
  mock_resource "azurerm_eventhub_namespace" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.EventHub/namespaces/evhns-example-test-example-region-001"
    }
  }
  mock_resource "azurerm_eventhub" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.EventHub/namespaces/evhns-example-test-example-region-001/eventhubs/evh"
    }
  }
}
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

# The module has no public path, so the default action is Allow, which is what
# Azure holds (see main.tf).
run "EH_STD_001_public_access_off" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.public_network_access_enabled) == false
    error_message = "EH-STD-001: public network access must be off."
  }
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rulesets[0].public_network_access_enabled) == false
    error_message = "EH-STD-001: public network access must be off in the network rules."
  }
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rulesets[0].default_action) == "Allow"
    error_message = "EH-STD-001: with no public path, send the default action Azure holds (Allow), or every later plan shows a change."
  }
}

run "EH_STD_002_private_endpoint_with_private_dns" {
  command = apply
  assert {
    condition     = length(module.namespace.private_endpoints) == 1
    error_message = "EH-STD-002: expected exactly one private endpoint."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.private_endpoints) : pe.subnet_id == var.private_endpoint_subnet_id])
    error_message = "EH-STD-002: the private endpoint must use the subnet supplied."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.private_endpoints) : contains(pe.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id)])
    error_message = "EH-STD-002: the private endpoint must register in the private DNS zone supplied."
  }
}

run "EH_STD_003_trusted_service_bypass_off" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rulesets[0].trusted_service_access_enabled) == false
    error_message = "EH-STD-003: the trusted Microsoft services bypass must be off."
  }
}

run "EH_STD_003_trusted_service_bypass_follows_exception" {
  command = apply
  variables { trusted_service_access_enabled = true }
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rulesets[0].trusted_service_access_enabled) == true
    error_message = "EH-STD-003: an approved exception must be able to turn the bypass on."
  }
}

run "EH_STD_004_sas_off" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.local_authentication_enabled) == false
    error_message = "EH-STD-004: SAS keys must be off."
  }
}

run "EH_STD_005_minimum_tls_1_2" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.minimum_tls_version) == "1.2"
    error_message = "EH-STD-005: minimum TLS must be 1.2."
  }
}

run "EH_STD_007_namespace_and_private_endpoint_tagged" {
  command = apply
  assert {
    condition     = alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(nonsensitive(module.namespace.resource.tags)[key])) > 0, false)])
    error_message = "EH-STD-007: the namespace needs non-blank cost_centre, owner, environment and data_classification tags."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.private_endpoints) : alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(pe.tags[key])) > 0, false)])])
    error_message = "EH-STD-007: the private endpoint needs the same tags."
  }
}

run "EH_STD_007_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "EH_STD_008_standard_tier_or_higher" {
  command = apply
  assert {
    condition     = contains(["Standard", "Premium"], module.namespace.resource.sku)
    error_message = "EH-STD-008: use the Standard tier or higher."
  }
}

run "EH_STD_008_basic_rejected" {
  command = plan
  variables { sku = "Basic" }
  expect_failures = [var.sku]
}

run "lock_read_only_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

# These read only the input. They are not named for EH-STD-009 because they
# cannot show the lock in the plan (see the note at the top of this file).
run "lock_input_defaults_to_can_not_delete" {
  command = plan
  assert {
    condition     = var.lock != null && var.lock.kind == "CanNotDelete"
    error_message = "Lock input: omitting lock must default to CanNotDelete. This does not prove the lock is planned."
  }
}

run "lock_input_null_drops_the_lock" {
  command = plan
  variables { lock = null }
  assert {
    condition     = var.lock == null
    error_message = "Lock input: an explicit null is the only way to drop the lock, and needs an approved exception."
  }
}

# Version 2 requirement IDs that have a run of their own name.

run "EH_STD_014_private_dns_zone_group_on_the_private_endpoint" {
  command = apply
  assert {
    condition     = length(module.namespace.private_endpoints) == 1
    error_message = "EH-STD-014: expected exactly one private endpoint."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.private_endpoints) : length(pe.private_dns_zone_group) == 1 && contains(pe.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id)])
    error_message = "EH-STD-014: the private endpoint needs a DNS zone group that links the private DNS zone supplied."
  }
}

run "EH_STD_017_private_endpoint_tagged" {
  command = apply
  assert {
    condition     = length(module.namespace.private_endpoints) == 1
    error_message = "EH-STD-017: expected exactly one private endpoint."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.private_endpoints) : alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(pe.tags[key])) > 0 && pe.tags[key] == var.tags[key], false)])])
    error_message = "EH-STD-017: the private endpoint needs non-blank cost_centre, owner, environment and data_classification tags that match the tags supplied."
  }
}

# Input rules.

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

# Planned resources the module writes itself.

run "consumer_groups_created" {
  command = plan
  assert {
    condition     = length(azurerm_eventhub_consumer_group.this) == 2
    error_message = "One consumer group resource per listed group."
  }
}

run "standard_capacity_three_accepted" {
  command = apply
  variables { capacity = 3 }
  assert {
    condition     = nonsensitive(module.namespace.resource.capacity) == 3
    error_message = "Standard takes any whole number up to 40."
  }
}

run "premium_limits_accepted" {
  command = apply
  variables {
    sku        = "Premium"
    capacity   = 16
    event_hubs = { evh-telemetry-test-example-region-001 = { partition_count = 100, message_retention_days = 90 } }
  }
  assert {
    condition     = module.namespace.resource.sku == "Premium" && nonsensitive(module.namespace.resource.capacity) == 16
    error_message = "Premium limits must plan."
  }
}
