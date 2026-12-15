mock_provider "azapi" {}
mock_provider "azurerm" {
  mock_data "azurerm_client_config" {
    defaults = { subscription_id = "00000000-0000-0000-0000-000000000000" }
  }
}

variables {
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

run "ESAN_STD_002_bind_private_path" {
  command = plan
  assert {
    condition     = azurerm_private_endpoint.service.subnet_id == var.private_endpoint_subnet_id && azurerm_private_endpoint.service.private_service_connection[0].private_connection_resource_id == var.elastic_san_id && one(azurerm_private_endpoint.service.private_service_connection[0].subresource_names) == azurerm_elastic_san_volume_group.this.name && toset(azurerm_private_endpoint.service.private_dns_zone_group[0].private_dns_zone_ids) == toset([var.private_dns_zone_id]) && !azurerm_private_endpoint.service.private_service_connection[0].is_manual_connection
    error_message = "Connect only the selected subresource and bind the required private DNS zones."
  }
}

run "platform_key" {
  command = plan
  assert {
    condition     = azurerm_elastic_san_volume_group.this.encryption_type == "EncryptionAtRestWithPlatformKey" && azurerm_elastic_san_volume_group.this.protocol_type == "Iscsi" && azurerm_elastic_san_volume_group.this.elastic_san_id == var.elastic_san_id
    error_message = "Select platform encryption on the existing SAN."
  }
}

run "endpoint_tags" {
  command = plan
  assert {
    condition     = azurerm_private_endpoint.service.tags == var.tags
    error_message = "Carry the cost tags on the endpoint."
  }
}

run "refuse_duplicate_tag_key" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal", OWNER = "other" } }
  expect_failures = [var.tags]
}

run "refuse_name" {
  command = plan
  variables { name = "invalid name" }
  expect_failures = [var.name]
}

run "refuse_tags" {
  command = plan
  variables { tags = {} }
  expect_failures = [var.tags]
}

run "refuse_elastic_san_id" {
  command = plan
  variables { elastic_san_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.elastic_san_id]
}

run "refuse_transport_exception_ref" {
  command = plan
  variables { transport_exception_ref = " " }
  expect_failures = [var.transport_exception_ref]
}

run "refuse_private_san_review_ref" {
  command = plan
  variables { private_san_review_ref = " " }
  expect_failures = [var.private_san_review_ref]
}

run "refuse_private_endpoint_subnet_id" {
  command = plan
  variables { private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.private_endpoint_subnet_id]
}

run "refuse_private_dns_zone_id" {
  command = plan
  variables { private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.private_dns_zone_id]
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
  assert {
    condition     = azapi_resource.san[0].body.properties.baseSizeTiB == 1 && azapi_resource.san[0].body.properties.extendedCapacitySizeTiB == 1 && azapi_resource.san[0].tags == var.tags
    error_message = "Preserve separate base and extended capacity and ownership tags."
  }
}

run "ESAN_STD_003_private_by_creation" {
  command = plan
  variables {
    elastic_san_id = null
    managed_san    = { name = "sanexample", base_size_tib = 1, volumes_gib = { journal = 16 } }
  }
  assert {
    condition     = azapi_resource.san[0].body.properties.publicNetworkAccess == "Disabled" && azapi_resource.san[0].body.properties.sku.name == "Premium_ZRS" && azapi_resource.san[0].body.properties.extendedCapacitySizeTiB == 0
    error_message = "Create a private zone-redundant SAN without unrequested extra capacity."
  }
}

run "existing_parent_remains_external" {
  command = plan
  assert {
    condition     = length(azapi_resource.san) == 0 && length(azurerm_elastic_san_volume.this) == 0 && output.san_id == var.elastic_san_id
    error_message = "The existing SAN profile cannot create or take over parent storage."
  }
}

run "refuse_two_parents" {
  command = plan
  variables {
    managed_san = { name = "sanexample", base_size_tib = 1, volumes_gib = { journal = 128 } }
  }
  expect_failures = [var.managed_san]
}

run "refuse_no_parent" {
  command = plan
  variables {
    elastic_san_id = null
  }
  expect_failures = [var.managed_san]
}

run "refuse_oversubscribed" {
  command = plan
  variables {
    elastic_san_id = null
    managed_san    = { name = "sanexample", base_size_tib = 1, volumes_gib = { journal = 800, payload = 512 } }
  }
  expect_failures = [var.managed_san]
}

run "refuse_fractional" {
  command = plan
  variables {
    elastic_san_id = null
    managed_san    = { name = "sanexample", base_size_tib = 1, volumes_gib = { journal = 3.5 } }
  }
  expect_failures = [var.managed_san]
}

run "refuse_no_volumes" {
  command = plan
  variables {
    elastic_san_id = null
    managed_san    = { name = "sanexample", base_size_tib = 1, volumes_gib = {} }
  }
  expect_failures = [var.managed_san]
}

run "reject_foreign_provider_subscription" {
  command = plan
  override_data {
    target = data.azurerm_client_config.current
    values = { subscription_id = "00000000-0000-0000-0000-000000000099" }
  }
  expect_failures = [data.azurerm_client_config.current]
}

run "reject_foreign_existing_san" {
  command = plan
  variables {
    elastic_san_id = "/subscriptions/00000000-0000-0000-0000-000000000099/resourceGroups/rg-example/providers/Microsoft.ElasticSan/elasticSans/san-example"
  }
  expect_failures = [data.azurerm_client_config.current]
}
