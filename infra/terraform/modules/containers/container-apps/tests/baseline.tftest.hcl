# Plan only. Overrides expose the target IDs so tests check resource wiring.
mock_provider "azurerm" {
  override_during = plan

  # A mock fills an unset optional value with a placeholder, so a test can tell "unset" from "Dedicated".
  mock_resource "azurerm_monitor_diagnostic_setting" {
    defaults = { log_analytics_destination_type = "unset" }
  }

  mock_resource "azurerm_container_app_environment" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.App/managedEnvironments/cae-example"
    }
  }

  mock_resource "azurerm_container_app" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.App/containerApps/ca-example"
    }
  }
}

variables {
  resource_group_name        = "rg-example"
  location                   = "exampleregion"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-endpoints"
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-test"
  tags = {
    cost_centre         = "example"
    owner               = "example"
    environment         = "test"
    data_classification = "internal"
  }
  app_name                 = "ca-example"
  environment_name         = "cae-example"
  revision_suffix          = "r01"
  infrastructure_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-apps"
  private_dns_zone_id      = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.exampleregion.azurecontainerapps.io"
  pull_identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-pull"
  registry_login_server    = "acrexample.azurecr.io"
  image_repository         = "orders/api"
  image_digest             = "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  target_port              = 8080
  concurrent_requests      = 25
}

run "CONTAINERAPPS_STD_001_zonal_consumption" {
  command = plan
  assert {
    condition     = azurerm_container_app_environment.this.zone_redundancy_enabled && azurerm_container_app_environment.this.infrastructure_subnet_id == var.infrastructure_subnet_id
    error_message = "Use the delegated subnet and enable zone redundancy."
  }
  assert {
    condition     = one(azurerm_container_app_environment.this.workload_profile).workload_profile_type == "Consumption" && one(azurerm_container_app_environment.this.workload_profile).name == "Consumption"
    error_message = "Create an explicit Consumption workload profile."
  }
  assert {
    condition     = azurerm_container_app.this.container_app_environment_id == azurerm_container_app_environment.this.id && azurerm_container_app.this.workload_profile_name == "Consumption"
    error_message = "Place the app on the managed environment."
  }
}

run "CONTAINERAPPS_STD_002_private_access" {
  command = plan
  assert {
    condition     = azurerm_container_app_environment.this.public_network_access == "Disabled" && !azurerm_container_app_environment.this.internal_load_balancer_enabled
    error_message = "Disable public access on the external environment."
  }
  assert {
    condition     = azurerm_private_endpoint.this.subnet_id == var.private_endpoint_subnet_id
    error_message = "Use the supplied endpoint subnet."
  }
  assert {
    condition     = azurerm_private_endpoint.this.private_service_connection[0].private_connection_resource_id == azurerm_container_app_environment.this.id && !azurerm_private_endpoint.this.private_service_connection[0].is_manual_connection
    error_message = "Connect to this resource using automatic approval."
  }
  assert {
    condition     = one(azurerm_private_endpoint.this.private_service_connection[0].subresource_names) == "managedEnvironments"
    error_message = "Check the Private Link subresource."
  }
  assert {
    condition     = one(azurerm_private_endpoint.this.private_dns_zone_group[0].private_dns_zone_ids) == var.private_dns_zone_id
    error_message = "Attach the supplied private zone."
  }
}

run "CONTAINERAPPS_STD_003_transport" {
  command = plan
  assert {
    condition     = azurerm_container_app_environment.this.mutual_tls_enabled
    error_message = "Request mutual TLS and peer encryption."
  }
  assert {
    condition     = azurerm_container_app.this.ingress[0].external_enabled && !azurerm_container_app.this.ingress[0].allow_insecure_connections
    error_message = "Allow private endpoint clients without serving insecure traffic."
  }
  assert {
    condition     = azurerm_container_app.this.ingress[0].transport == "http" && azurerm_container_app.this.ingress[0].target_port == 8080
    error_message = "Send HTTP ingress traffic to the application listener."
  }
}

run "CONTAINERAPPS_STD_005_pull_approved_digest" {
  command = plan
  assert {
    condition     = azurerm_container_app.this.identity[0].type == "UserAssigned" && one(azurerm_container_app.this.identity[0].identity_ids) == var.pull_identity_id
    error_message = "Assign only the supplied identity."
  }
  assert {
    condition     = one(azurerm_container_app.this.registry).identity == var.pull_identity_id && one(azurerm_container_app.this.registry).server == "acrexample.azurecr.io"
    error_message = "Pull through the assigned identity."
  }
  assert {
    condition     = azurerm_container_app.this.template[0].container[0].image == "acrexample.azurecr.io/orders/api@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    error_message = "Use the authorised repository and immutable digest."
  }
  assert {
    condition     = azurerm_container_app.this.revision_mode == "Single" && azurerm_container_app.this.template[0].revision_suffix == "r01"
    error_message = "Give this revision a unique suffix in single mode."
  }
  assert {
    condition     = one(azurerm_container_app.this.ingress[0].traffic_weight).latest_revision && one(azurerm_container_app.this.ingress[0].traffic_weight).percentage == 100
    error_message = "The ingress block must route to the latest revision."
  }
}

run "CONTAINERAPPS_STD_008_console_and_system" {
  command = plan
  assert {
    condition     = azurerm_container_app_environment.this.logs_destination == "azure-monitor" && azurerm_monitor_diagnostic_setting.this.target_resource_id == azurerm_container_app_environment.this.id
    error_message = "Use Azure Monitor at environment scope."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.this.log_analytics_workspace_id == var.log_analytics_workspace_id
    error_message = "Send logs to the designated workspace."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.this.log_analytics_destination_type == "unset"
    error_message = "Leave the destination type unset. Azure does not keep Dedicated for these categories, so setting it shows as drift on the next plan."
  }
  assert {
    condition     = toset([for log in azurerm_monitor_diagnostic_setting.this.enabled_log : log.category]) == toset(["ContainerAppConsoleLogs", "ContainerAppSystemLogs"])
    error_message = "Collect both required categories."
  }
}

run "CONTAINERAPPS_STD_010_replica_floor" {
  command = plan
  assert {
    condition     = azurerm_container_app.this.template[0].min_replicas == 2 && azurerm_container_app.this.template[0].max_replicas == 10
    error_message = "Check the default replica floor and ceiling."
  }
  assert {
    condition     = azurerm_container_app.this.template[0].http_scale_rule[0].concurrent_requests == "25"
    error_message = "Pass the HTTP scale threshold as a string."
  }
  assert {
    condition     = azurerm_container_app.this.template[0].container[0].cpu == 0.5 && azurerm_container_app.this.template[0].container[0].memory == "1Gi"
    error_message = "Use the selected Consumption allocation."
  }
}

run "CONTAINERAPPS_STD_010_replica_boundary" {
  command = plan
  variables {
    min_replicas        = 30
    max_replicas        = 30
    concurrent_requests = 1000
  }
  assert {
    condition     = azurerm_container_app.this.template[0].min_replicas == 30 && azurerm_container_app.this.template[0].max_replicas == 30
    error_message = "Allow equal limits up to the candidate cap."
  }
  assert {
    condition     = azurerm_container_app.this.template[0].http_scale_rule[0].concurrent_requests == "1000"
    error_message = "Check the upper concurrency boundary."
  }
}

run "CONTAINERAPPS_STD_011_private_health_listener" {
  command = plan
  assert {
    condition     = azurerm_container_app.this.template[0].container[0].startup_probe[0].transport == "HTTP" && azurerm_container_app.this.template[0].container[0].startup_probe[0].port == 8081 && azurerm_container_app.this.template[0].container[0].startup_probe[0].path == "/startup"
    error_message = "Check the startup listener and path."
  }
  assert {
    condition     = azurerm_container_app.this.template[0].container[0].startup_probe[0].interval_seconds == 5 && azurerm_container_app.this.template[0].container[0].startup_probe[0].failure_count_threshold == 24
    error_message = "Allow for cold starts before restarting a replica."
  }
  assert {
    condition     = azurerm_container_app.this.template[0].container[0].liveness_probe[0].transport == "HTTP" && azurerm_container_app.this.template[0].container[0].liveness_probe[0].port == 8081 && azurerm_container_app.this.template[0].container[0].liveness_probe[0].path == "/live"
    error_message = "Check the liveness listener and path."
  }
  assert {
    condition     = azurerm_container_app.this.template[0].container[0].readiness_probe[0].transport == "HTTP" && azurerm_container_app.this.template[0].container[0].readiness_probe[0].port == 8081 && azurerm_container_app.this.template[0].container[0].readiness_probe[0].path == "/ready"
    error_message = "Check the readiness listener and path."
  }
}

run "CONTAINERAPPS_STD_014_cost_and_ownership" {
  command = plan
  assert {
    condition     = azurerm_container_app.this.tags == var.tags
    error_message = "Pass all four tags to azurerm_container_app.this."
  }
  assert {
    condition     = azurerm_container_app_environment.this.tags == var.tags
    error_message = "Pass all four tags to azurerm_container_app_environment.this."
  }
  assert {
    condition     = azurerm_private_endpoint.this.tags == var.tags
    error_message = "Pass all four tags to azurerm_private_endpoint.this."
  }
}

run "CONTAINERAPPS_STD_001_shared_subnet" {
  command = plan
  variables { infrastructure_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-endpoints" }
  expect_failures = [var.infrastructure_subnet_id]
}

run "CONTAINERAPPS_STD_002_wrong_region" {
  command = plan
  variables { private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.otherregion.azurecontainerapps.io" }
  expect_failures = [var.private_dns_zone_id]
}

run "CONTAINERAPPS_STD_003_health_exposed" {
  command = plan
  variables { target_port = 8081 }
  expect_failures = [var.target_port]
}

run "CONTAINERAPPS_STD_005_tag" {
  command = plan
  variables { image_digest = "latest" }
  expect_failures = [var.image_digest]
}

run "CONTAINERAPPS_STD_005_truncated_digest" {
  command = plan
  variables { image_digest = "sha256:abc" }
  expect_failures = [var.image_digest]
}

run "CONTAINERAPPS_STD_005_double_hyphen" {
  command = plan
  variables { revision_suffix = "bad--revision" }
  expect_failures = [var.revision_suffix]
}

run "CONTAINERAPPS_STD_005_external_registry" {
  command = plan
  variables { registry_login_server = "example.invalid" }
  expect_failures = [var.registry_login_server]
}

run "CONTAINERAPPS_STD_005_repository_tag" {
  command = plan
  variables { image_repository = "orders/api:latest" }
  expect_failures = [var.image_repository]
}

run "CONTAINERAPPS_STD_005_registry_not_identity" {
  command = plan
  variables { pull_identity_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ContainerRegistry/registries/acrexample" }
  expect_failures = [var.pull_identity_id]
}

run "CONTAINERAPPS_STD_008_bad_workspace" {
  command = plan
  variables { log_analytics_workspace_id = "logs" }
  expect_failures = [var.log_analytics_workspace_id]
}

run "CONTAINERAPPS_STD_010_one_replica" {
  command = plan
  variables { min_replicas = 1 }
  expect_failures = [var.min_replicas]
}

run "CONTAINERAPPS_STD_010_inverted_range" {
  command = plan
  variables { max_replicas = 1 }
  expect_failures = [var.max_replicas]
}

run "CONTAINERAPPS_STD_010_over_limit" {
  command = plan
  variables { max_replicas = 31 }
  expect_failures = [var.max_replicas]
}

run "CONTAINERAPPS_STD_010_no_concurrency" {
  command = plan
  variables { concurrent_requests = 0 }
  expect_failures = [var.concurrent_requests]
}

run "CONTAINERAPPS_STD_014_blank_tag" {
  command = plan
  variables { tags = { owner = " ", cost_centre = "a", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "CONTAINERAPPS_STD_015_own_virtual_network" {
  command = plan
  assert {
    condition     = azurerm_container_app_environment.this.infrastructure_subnet_id == var.infrastructure_subnet_id
    error_message = "Deploy the environment into the supplied subnet of your own virtual network."
  }
}

run "CONTAINERAPPS_STD_016_workload_profiles_environment" {
  command = plan
  assert {
    condition     = length(azurerm_container_app_environment.this.workload_profile) == 1
    error_message = "Declare a workload profile so the environment is a workload profiles environment."
  }
  assert {
    condition     = azurerm_container_app.this.workload_profile_name == one(azurerm_container_app_environment.this.workload_profile).name
    error_message = "Place the app on a declared workload profile."
  }
}

run "CONTAINERAPPS_STD_019_private_endpoint" {
  command = plan
  assert {
    condition     = azurerm_private_endpoint.this.private_service_connection[0].private_connection_resource_id == azurerm_container_app_environment.this.id && one(azurerm_private_endpoint.this.private_service_connection[0].subresource_names) == "managedEnvironments"
    error_message = "Create a private endpoint to the managed environment."
  }
  assert {
    condition     = one(one(azurerm_private_endpoint.this.private_dns_zone_group).private_dns_zone_ids) == var.private_dns_zone_id
    error_message = "Register the endpoint in the supplied private DNS zone."
  }
}

run "CONTAINERAPPS_STD_020_peer_encryption" {
  command = plan
  assert {
    condition     = azurerm_container_app_environment.this.mutual_tls_enabled == true
    error_message = "Turn on peer authentication and peer encryption."
  }
}

run "CONTAINERAPPS_STD_022_user_assigned_pull_identity" {
  command = plan
  assert {
    condition     = azurerm_container_app.this.identity[0].type == "UserAssigned" && one(azurerm_container_app.this.identity[0].identity_ids) == var.pull_identity_id
    error_message = "Use a user-assigned managed identity."
  }
  assert {
    condition     = one(azurerm_container_app.this.registry).identity == var.pull_identity_id
    error_message = "Pull images with that identity."
  }
}

# Covers only the diagnostic setting the module creates. Whether the workspace is
# reached by Private Link depends on the supplied workspace and network, which a
# mock cannot show.
run "CONTAINERAPPS_STD_027_diagnostic_setting_to_workspace" {
  command = plan
  assert {
    condition     = azurerm_monitor_diagnostic_setting.this.target_resource_id == azurerm_container_app_environment.this.id && azurerm_monitor_diagnostic_setting.this.log_analytics_workspace_id == var.log_analytics_workspace_id
    error_message = "Send the environment logs to the supplied workspace with a diagnostic setting."
  }
}

run "CONTAINERAPPS_STD_033_readiness_probe" {
  command = plan
  assert {
    condition     = length(azurerm_container_app.this.template[0].container[0].readiness_probe) == 1 && azurerm_container_app.this.template[0].container[0].readiness_probe[0].path == "/ready"
    error_message = "Define a readiness probe on the app container."
  }
}

run "CONTAINERAPPS_STD_034_startup_probe" {
  command = plan
  assert {
    condition     = length(azurerm_container_app.this.template[0].container[0].startup_probe) == 1 && azurerm_container_app.this.template[0].container[0].startup_probe[0].path == "/startup"
    error_message = "Define a startup probe on the app container."
  }
}

# Covers only that a scale rule exists and carries the supplied threshold. A load
# test cannot run against a mock.
run "CONTAINERAPPS_STD_047_scale_rule" {
  command = plan
  assert {
    condition     = length(azurerm_container_app.this.template[0].http_scale_rule) == 1 && azurerm_container_app.this.template[0].http_scale_rule[0].concurrent_requests == tostring(var.concurrent_requests)
    error_message = "Define an HTTP scale rule from the supplied concurrency."
  }
}
