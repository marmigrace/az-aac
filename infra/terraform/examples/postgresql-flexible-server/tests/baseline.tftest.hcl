mock_provider "azurerm" {}
mock_provider "azapi" {}
mock_provider "random" {}

variables {
  subscription_id     = "mock-subscription"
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

run "module_wiring" {
  command = plan
  assert {
    condition     = output.name == var.name
    error_message = "The root must pass the server name through."
  }
}
