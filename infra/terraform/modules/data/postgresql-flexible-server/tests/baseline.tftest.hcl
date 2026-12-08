# IDs are placeholders. Mock providers make no Azure calls.
mock_provider "azurerm" {}
mock_provider "azapi" {}
mock_provider "random" {}

variables {
  name                = "example-psql"
  resource_group_name = "example"
  location            = "example-region"
  sku_name            = "GP_Standard_D4ds_v5"
  server_version      = "16"
  storage_mb          = 131072
  entra_administrator = {
    tenant_id      = "00000000-0000-0000-0000-000000000000"
    object_id      = "00000000-0000-0000-0000-000000000000"
    principal_name = "example-database-admins"
  }
  private_endpoint_subnet_id = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.Network/virtualNetworks/example/subnets/data"
  private_dns_zone_id        = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.Network/privateDnsZones/privatelink.postgres.database.azure.com"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "secure_defaults" {
  command = plan
  assert {
    condition = (
      local.authentication.active_directory_auth_enabled == true &&
      local.authentication.password_auth_enabled == false &&
      local.high_availability.mode == "ZoneRedundant" &&
      local.private_endpoints["server"].subnet_resource_id == var.private_endpoint_subnet_id &&
      local.ad_administrator["primary"].principal_type == "Group"
    )
    error_message = "Entra only, zone redundant and reached by private endpoint."
  }
  assert {
    condition     = var.enable_telemetry == false && var.backup_retention_days == 7 && var.geo_redundant_backup_enabled == false
    error_message = "Telemetry is off and backup settings are explicit."
  }
  assert {
    condition     = var.maintenance_window == null
    error_message = "Azure's system-managed maintenance schedule is the default."
  }
}

run "no_high_availability" {
  command = plan
  variables { high_availability_mode = null }
  assert {
    condition     = local.high_availability == null
    error_message = "High availability must be removable for non-production."
  }
}

run "burstable_rejected" {
  command = plan
  variables { sku_name = "B_Standard_B1ms" }
  expect_failures = [var.sku_name]
}

run "short_retention" {
  command = plan
  variables { backup_retention_days = 1 }
  expect_failures = [var.backup_retention_days]
}

run "bad_subnet" {
  command = plan
  variables { private_endpoint_subnet_id = "example" }
  expect_failures = [var.private_endpoint_subnet_id]
}

run "missing_tag" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}
