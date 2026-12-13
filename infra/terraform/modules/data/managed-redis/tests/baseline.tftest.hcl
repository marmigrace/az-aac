mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_managed_redis" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Cache/redisEnterprise/dataexample" }
  }
}

variables {
  name                       = "dataexample"
  resource_group_name        = "rg-example"
  location                   = "example"
  tags                       = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.redis.azure.net"
}

run "AMR_STD_001_bind_private_path" {
  command = plan
  assert {
    condition     = azurerm_private_endpoint.service.subnet_id == var.private_endpoint_subnet_id && azurerm_private_endpoint.service.private_service_connection[0].private_connection_resource_id == azurerm_managed_redis.this.id && one(azurerm_private_endpoint.service.private_service_connection[0].subresource_names) == "redisEnterprise" && toset(azurerm_private_endpoint.service.private_dns_zone_group[0].private_dns_zone_ids) == toset([var.private_dns_zone_id]) && !azurerm_private_endpoint.service.private_service_connection[0].is_manual_connection
    error_message = "Connect only the selected subresource and bind the required private DNS zones."
  }
}

run "AMR_STD_002_deny_public_clients" {
  command = plan
  assert {
    condition     = azurerm_managed_redis.this.public_network_access == "Disabled"
    error_message = "Block public connectivity."
  }
}

run "AMR_STD_004_disable_keys" {
  command = plan
  assert {
    condition     = !azurerm_managed_redis.this.default_database[0].access_keys_authentication_enabled
    error_message = "Do not allow access keys."
  }
}

run "AMR_STD_006_encrypted_clients" {
  command = plan
  assert {
    condition     = azurerm_managed_redis.this.default_database[0].client_protocol == "Encrypted"
    error_message = "Reject plaintext client protocol."
  }
}

run "AMR_STD_007_redundant_cache" {
  command = plan
  assert {
    condition     = azurerm_managed_redis.this.high_availability_enabled
    error_message = "Enable high availability on the cache."
  }
}

run "cache_miss_contract" {
  command = plan
  assert {
    condition     = azurerm_managed_redis.this.sku_name == "Balanced_B3" && azurerm_managed_redis.this.default_database[0].clustering_policy == "OSSCluster" && azurerm_managed_redis.this.default_database[0].eviction_policy == "NoEviction"
    error_message = "Use the agreed cluster routing, capacity and eviction policy."
  }
}

run "AMR_STD_017_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_managed_redis.this.tags == var.tags && azurerm_private_endpoint.service.tags == var.tags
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

run "refuse_private_dns_zone_id" {
  command = plan
  variables { private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.private_dns_zone_id]
}
