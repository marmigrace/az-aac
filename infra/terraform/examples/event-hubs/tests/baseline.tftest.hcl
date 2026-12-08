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
  subscription_id     = "mock-subscription"
  name                = "evhns-example-test-example-region-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  sku                 = "Standard"
  capacity            = 1
  event_hubs = {
    evh-telemetry-test-example-region-001 = { partition_count = 2, message_retention_days = 1, consumer_groups = ["evhcg-analytics-test-example-region-001"] }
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

# The root outputs the namespace ID itself, so a pattern need not derive it from
# an event hub ID. The mock gives the namespace this ID when it is applied.
run "namespace_id_is_output" {
  command = apply
  assert {
    condition     = endswith(output.id, "/providers/Microsoft.EventHub/namespaces/evhns-example-test-example-region-001")
    error_message = "The root must output the ID of the namespace."
  }
  assert {
    condition     = length(output.event_hub_ids) == 1
    error_message = "The root must output one ID per event hub."
  }
}

# A test cannot read child module inputs, so this proves only that non-default
# values apply. scripts/tests/test_secure_module_settings.py checks the wiring.
run "non_default_inputs_plan" {
  command = apply
  variables {
    maximum_throughput_units       = 4
    trusted_service_access_enabled = true
    lock                           = { name = "lock-example" }
  }
  assert {
    condition     = output.name == var.name
    error_message = "Non-default values must apply."
  }
}

# Dropping the lock needs an approved exception (EH-STD-009).
run "lock_opt_out_applies" {
  command = apply
  variables { lock = null }
  assert {
    condition     = output.name == var.name
    error_message = "An explicit null lock must apply."
  }
}
