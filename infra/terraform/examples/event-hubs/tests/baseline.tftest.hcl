mock_provider "azurerm" {}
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

run "module_wiring" {
  command = plan
  assert {
    condition     = output.name == var.name
    error_message = "The root must pass the namespace name through."
  }
}

# A test cannot read child module inputs, so this only proves that non-default
# values plan. scripts/tests/test_secure_module_settings.py checks the wiring.
run "non_default_inputs_plan" {
  command = plan
  variables {
    maximum_throughput_units       = 4
    trusted_service_access_enabled = true
    lock                           = {}
  }
  assert {
    condition     = output.name == var.name
    error_message = "Non-default values must plan."
  }
}
