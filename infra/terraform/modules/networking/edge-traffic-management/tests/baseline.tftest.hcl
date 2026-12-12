# Only plan against the AzureRM mock. All identifiers and endpoints are synthetic.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_traffic_manager_profile" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/trafficManagerProfiles/traf-example-test-001" }
  }
}

variables {
  name                = "traf-example-test-001"
  endpoints           = { primary = "one.example.test", secondary = "two.example.test" }
  probe_path          = "/ready"
  resource_group_name = "rg-example-test-example-region-001"
  tags = {
    owner               = "platform"
    environment         = "test"
    cost_centre         = "shared"
    data_classification = "internal"
  }
}

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_traffic_manager_profile.this.tags == var.tags
    error_message = "Each taggable resource must receive every supplied tag."
  }
}

run "GR_003_missing_tag" {
  command = plan
  variables { tags = { owner = "platform" } }
  expect_failures = [var.tags]
}

run "GR_003_blank_tag" {
  command = plan
  variables { tags = { owner = "  ", environment = "test", data_classification = "internal", cost_centre = "shared" } }
  expect_failures = [var.tags]
}

run "GR_003_case_collision" {
  command = plan
  variables { tags = { owner = "platform", OWNER = "another", environment = "test", data_classification = "internal", cost_centre = "shared" } }
  expect_failures = [var.tags]
}

run "EDGE_STD_008_https_readiness" {
  command = plan

  assert {
    condition     = azurerm_traffic_manager_profile.this.monitor_config[0].protocol == "HTTPS" && azurerm_traffic_manager_profile.this.monitor_config[0].port == 443 && azurerm_traffic_manager_profile.this.monitor_config[0].path == "/ready" && one(azurerm_traffic_manager_profile.this.monitor_config[0].expected_status_code_ranges) == "200-200"
    error_message = "Use the application readiness response and reject redirects."
  }
}

run "EDGE_STD_008_probe_window" {
  command = plan

  assert {
    condition     = azurerm_traffic_manager_profile.this.monitor_config[0].interval_in_seconds == 30 && azurerm_traffic_manager_profile.this.monitor_config[0].timeout_in_seconds == 10 && azurerm_traffic_manager_profile.this.monitor_config[0].tolerated_number_of_failures == 3
    error_message = "Review the probe window before changing detection time."
  }
}

run "EDGE_STD_009_priority_failover" {
  command = plan

  assert {
    condition     = azurerm_traffic_manager_profile.this.traffic_routing_method == "Priority" && azurerm_traffic_manager_profile.this.profile_status == "Enabled" && azurerm_traffic_manager_profile.this.dns_config[0].ttl == 30 && azurerm_traffic_manager_profile.this.dns_config[0].relative_name == var.name && output.priorities.primary == 1 && output.priorities.secondary == 2
    error_message = "Check priority order and DNS caching policy before measuring failover."
  }
}

run "EDGE_STD_008_no_probe_bypass" {
  command = plan

  assert {
    condition     = length(azurerm_traffic_manager_external_endpoint.this) == 2 && alltrue([for key, origin in azurerm_traffic_manager_external_endpoint.this : origin.target == var.endpoints[key] && origin.enabled && !origin.always_serve_enabled])
    error_message = "Both named origins must be enabled and respect probe results."
  }
}

run "EDGE_STD_008_unsafe_query" {
  command = plan
  variables { probe_path = "/ready?secret=example" }
  expect_failures = [var.probe_path]
}

run "EDGE_STD_009_duplicate_origin" {
  command = plan
  variables { endpoints = { primary = "one.example.test", secondary = "ONE.example.test" } }
  expect_failures = [var.endpoints]
}

run "EDGE_STD_009_self_target" {
  command = plan
  variables { endpoints = { primary = "one.example.test", secondary = "TRAF-example-test-001.trafficmanager.net" } }
  expect_failures = [var.endpoints]
}

run "EDGE_STD_009_invalid_origin" {
  command = plan
  variables { endpoints = { primary = "one.example.test", secondary = "https://two.example.test/" } }
  expect_failures = [var.endpoints]
}

run "EDGE_STD_008_dns_label_limit" {
  command = plan
  variables { name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" }
  assert {
    condition     = length(azurerm_traffic_manager_profile.this.dns_config[0].relative_name) == 63
    error_message = "A 63-character DNS label should be usable."
  }
}

run "EDGE_STD_008_long_dns_label" {
  command = plan
  variables { name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" }
  expect_failures = [var.name]
}
