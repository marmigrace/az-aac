mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_kusto_cluster" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Kusto/clusters/dataexample" }
  }
}

variables {
  name                       = "dataexample"
  resource_group_name        = "rg-example"
  location                   = "example"
  tags                       = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  cluster_zone_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.example.kusto.windows.net"
  blob_zone_id               = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net"
  queue_zone_id              = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.queue.core.windows.net"
  table_zone_id              = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.table.core.windows.net"
}

run "ADX_STD_002_bind_private_path" {
  command = plan
  assert {
    condition     = azurerm_private_endpoint.service.subnet_id == var.private_endpoint_subnet_id && azurerm_private_endpoint.service.private_service_connection[0].private_connection_resource_id == azurerm_kusto_cluster.this.id && one(azurerm_private_endpoint.service.private_service_connection[0].subresource_names) == "cluster" && toset(azurerm_private_endpoint.service.private_dns_zone_group[0].private_dns_zone_ids) == toset([var.cluster_zone_id, var.blob_zone_id, var.queue_zone_id, var.table_zone_id]) && !azurerm_private_endpoint.service.private_service_connection[0].is_manual_connection
    error_message = "Connect only the selected subresource and bind the required private DNS zones."
  }
}

run "ADX_STD_003_disable_public_access" {
  command = plan
  assert {
    condition     = !azurerm_kusto_cluster.this.public_network_access_enabled
    error_message = "Reject public cluster access."
  }
}

run "ADX_STD_004_limit_outbound" {
  command = plan
  assert {
    condition     = azurerm_kusto_cluster.this.outbound_network_access_restricted && length(azurerm_kusto_cluster.this.allowed_fqdns) == 0
    error_message = "Do not add unapproved outbound exceptions."
  }
}

run "ADX_STD_005_single_tenant" {
  command = plan
  assert {
    condition     = length(azurerm_kusto_cluster.this.trusted_external_tenants) == 0
    error_message = "Trust only the local tenant."
  }
}

run "ADX_STD_007_encrypt_cache" {
  command = plan
  assert {
    condition     = azurerm_kusto_cluster.this.disk_encryption_enabled
    error_message = "Encrypt the cluster disk cache."
  }
}

run "ADX_STD_008_zone_placement" {
  command = plan
  assert {
    condition     = toset(azurerm_kusto_cluster.this.zones) == toset(["1", "2", "3"]) && azurerm_kusto_cluster.this.sku[0].capacity == 3 && azurerm_kusto_cluster.this.sku[0].name == "Standard_E8ads_v5"
    error_message = "Require three zones and the approved analytics node profile."
  }
}

run "ADX_STD_012_prevent_deletion" {
  command = plan
  assert {
    condition     = azurerm_management_lock.protect.scope == azurerm_kusto_cluster.this.id && azurerm_management_lock.protect.lock_level == "ReadOnly" && !azurerm_kusto_cluster.this.purge_enabled
    error_message = "Use a read-only management lock and leave purge off."
  }
}

run "ADX_STD_014_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_kusto_cluster.this.tags == var.tags && azurerm_private_endpoint.service.tags == var.tags
    error_message = "Tag all resources in scope with the agreed allocation and classification."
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
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = " " } }
  expect_failures = [var.tags]
}

run "refuse_private_endpoint_subnet_id" {
  command = plan
  variables { private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.private_endpoint_subnet_id]
}

run "refuse_cluster_zone_id" {
  command = plan
  variables { cluster_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.cluster_zone_id]
}

run "refuse_blob_zone_id" {
  command = plan
  variables { blob_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.blob_zone_id]
}

run "refuse_queue_zone_id" {
  command = plan
  variables { queue_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.queue_zone_id]
}

run "refuse_table_zone_id" {
  command = plan
  variables { table_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.table_zone_id]
}
