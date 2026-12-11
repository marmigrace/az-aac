mock_provider "azurerm" {
  mock_resource "azurerm_servicebus_namespace" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ServiceBus/namespaces/sbns-example-test-example-region-001"
    }
  }
  mock_resource "azurerm_servicebus_queue" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ServiceBus/namespaces/sbns-example-test-example-region-001/queues/sbq"
    }
  }
  mock_resource "azurerm_servicebus_topic" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ServiceBus/namespaces/sbns-example-test-example-region-001/topics/sbt"
    }
  }
}
mock_provider "azapi" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "sbns-example-test-example-region-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  capacity            = 1
  queues = {
    sbq-orders-test-example-region-001 = {}
  }
  topics = {
    sbt-events-test-example-region-001 = { subscriptions = { sbs-billing-test-example-region-001 = {} } }
  }
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.servicebus.windows.net"
  diagnostic_workspace_id    = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
  action_group_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Insights/actionGroups/ag-example-test-example-region-001"
  alert_thresholds = {
    active_messages        = 1000
    dead_lettered_messages = 1
    size_bytes             = 1000000000
    server_errors          = 1
    throttled_requests     = 1
    cpu_percent            = 70
    memory_percent         = 70
  }
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

# The root outputs the namespace ID itself, so a pattern need not derive it from
# a queue or topic ID. The mock gives the namespace this ID when it is applied.
run "namespace_id_is_output" {
  command = apply
  assert {
    condition     = endswith(output.id, "/providers/Microsoft.ServiceBus/namespaces/sbns-example-test-example-region-001")
    error_message = "The root must output the ID of the namespace."
  }
  assert {
    condition     = length(output.queue_ids) == 1 && length(output.topic_ids) == 1
    error_message = "The root must output one ID per queue and per topic."
  }
}

# A test cannot read child module inputs, so this proves only that non-default
# values apply. scripts/tests/test_service_bus_module_settings.py checks the wiring.
run "non_default_inputs_plan" {
  command = apply
  variables {
    trusted_service_access_enabled = true
    lock                           = { name = "lock-example" }
  }
  assert {
    condition     = output.name == var.name
    error_message = "Non-default values must apply."
  }
}

# Dropping the lock needs an approved exception (SB-STD-010).
run "lock_opt_out_applies" {
  command = apply
  variables { lock = null }
  assert {
    condition     = output.name == var.name
    error_message = "An explicit null lock must apply."
  }
}
