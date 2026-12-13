# Plan only. Overrides expose the target IDs so tests check resource wiring.
mock_provider "azurerm" {
  override_during = plan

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
  subscription_id            = "00000000-0000-0000-0000-000000000000"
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

run "CONTAINERAPPS_STD_005_pinned_image" {
  command = plan
  assert {
    condition     = output.image == "acrexample.azurecr.io/orders/api@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    error_message = "Preserve the digest in the app template."
  }
  assert {
    condition     = endswith(output.app_id, "/containerApps/ca-example") && endswith(output.environment_id, "/managedEnvironments/cae-example")
    error_message = "Export both service IDs."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables { subscription_id = "tenant-name" }
  expect_failures = [var.subscription_id]
}
