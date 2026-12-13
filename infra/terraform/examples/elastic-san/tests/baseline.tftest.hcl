mock_provider "azapi" {}
mock_provider "azurerm" {
  mock_data "azurerm_client_config" {
    defaults = { subscription_id = "00000000-0000-0000-0000-000000000000" }
  }
}

variables {
  subscription_id            = "00000000-0000-0000-0000-000000000000"
  name                       = "dataexample"
  resource_group_name        = "rg-example"
  location                   = "example"
  tags                       = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  elastic_san_id             = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ElasticSan/elasticSans/san-example"
  transport_exception_ref    = "change-example-23"
  private_san_review_ref     = "change-example-23"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net"
}

run "inspect_service_contract" {
  command = plan
  assert {
    condition     = output.group_name == var.name && output.encryption_type == "EncryptionAtRestWithPlatformKey"
    error_message = "The example must return the selected service profile."
  }
}

run "refuse_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}

run "refuse_cross_subscription_attachment" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}

run "ESAN_STD_016_managed_capacity" {
  command = plan
  variables {
    elastic_san_id = null
    managed_san = {
      name              = "sanexample"
      base_size_tib     = 1
      extended_size_tib = 1
      volumes_gib       = { journal = 256, payload = 1024 }
    }
  }
  assert {
    condition     = output.provisioned_volumes_gib["journal"] == 256 && output.provisioned_volumes_gib["payload"] == 1024 && length(output.provisioned_volumes_gib) == 2
    error_message = "Provision the named volumes with their exact requested sizes."
  }
}
