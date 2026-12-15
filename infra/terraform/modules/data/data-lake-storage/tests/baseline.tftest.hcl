mock_provider "azurerm" {
  override_during = plan

  # A mock fills an unset optional value with a placeholder, so a test can tell "unset" from "Dedicated".
  mock_resource "azurerm_monitor_diagnostic_setting" {
    defaults = { log_analytics_destination_type = "unset" }
  }
  mock_resource "azurerm_storage_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/dataexample" }
  }
}

variables {
  name                       = "dataexample"
  resource_group_name        = "rg-example"
  location                   = "example"
  tags                       = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  blob_zone_id               = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net"
  dfs_zone_id                = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.dfs.core.windows.net"
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-example"
  recovery_decision_ref      = "change-example-23"
  recovery_test_ref          = "change-example-23"
}

run "ADLS_STD_001_blob_and_dfs" {
  command = plan
  assert {
    condition     = alltrue([for k, z in { blob = var.blob_zone_id, dfs = var.dfs_zone_id } : azurerm_private_endpoint.service[k].subnet_id == var.private_endpoint_subnet_id && azurerm_private_endpoint.service[k].private_service_connection[0].private_connection_resource_id == azurerm_storage_account.this.id && one(azurerm_private_endpoint.service[k].private_service_connection[0].subresource_names) == k && one(azurerm_private_endpoint.service[k].private_dns_zone_group[0].private_dns_zone_ids) == z])
    error_message = "Use both approved private endpoints with their matching DNS zones."
  }
}

run "ADLS_STD_002_deny_public_network" {
  command = plan
  assert {
    condition     = !azurerm_storage_account.this.public_network_access_enabled && azurerm_storage_account.this.network_rules[0].default_action == "Deny" && one(azurerm_storage_account.this.network_rules[0].bypass) == "None" && length(azurerm_storage_account.this.network_rules[0].ip_rules) == 0 && length(azurerm_storage_account.this.network_rules[0].virtual_network_subnet_ids) == 0
    error_message = "Keep the account private without a network bypass."
  }
}

run "ADLS_STD_004_disable_shared_key" {
  command = plan
  assert {
    condition     = !azurerm_storage_account.this.shared_access_key_enabled && azurerm_storage_account.this.default_to_oauth_authentication && !azurerm_storage_account.this.local_user_enabled
    error_message = "Disable Shared Key and local users."
  }
}

run "ADLS_STD_005_deny_anonymous_reads" {
  command = plan
  assert {
    condition     = !azurerm_storage_account.this.allow_nested_items_to_be_public
    error_message = "Block anonymous blob reads."
  }
}

run "ADLS_STD_006_secure_transfer" {
  command = plan
  assert {
    condition     = azurerm_storage_account.this.https_traffic_only_enabled
    error_message = "Require secure transfer."
  }
}

run "ADLS_STD_007_tls_floor" {
  command = plan
  assert {
    condition     = azurerm_storage_account.this.min_tls_version == "TLS1_2"
    error_message = "Require TLS 1.2."
  }
}

run "ADLS_STD_008_zone_redundancy" {
  command = plan
  assert {
    condition     = azurerm_storage_account.this.account_replication_type == "ZRS" && azurerm_storage_account.this.account_tier == "Standard"
    error_message = "Use a Standard zone-redundant account."
  }
}

run "ADLS_STD_011_container_recovery" {
  command = plan
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].container_delete_retention_policy[0].days == 14
    error_message = "Retain deleted containers for 14 days."
  }
}

run "ADLS_STD_012_blob_recovery" {
  command = plan
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].delete_retention_policy[0].days == 14
    error_message = "Retain deleted blobs for 14 days."
  }
}

run "ADLS_STD_013_lock_account" {
  command = plan
  assert {
    condition     = azurerm_management_lock.protect.scope == azurerm_storage_account.this.id && azurerm_management_lock.protect.lock_level == "CanNotDelete"
    error_message = "Lock the storage account against management deletion."
  }
}

run "ADLS_STD_014_operation_logs" {
  command = plan
  assert {
    condition     = azurerm_monitor_diagnostic_setting.blob.target_resource_id == "${azurerm_storage_account.this.id}/blobServices/default" && azurerm_monitor_diagnostic_setting.blob.log_analytics_workspace_id == var.log_analytics_workspace_id && toset([for l in azurerm_monitor_diagnostic_setting.blob.enabled_log : l.category]) == toset(["StorageRead", "StorageWrite", "StorageDelete"])
    error_message = "Export read, write and deletion events for the Blob service."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.blob.log_analytics_destination_type == "unset"
    error_message = "Leave the destination type unset. Azure does not keep Dedicated for Storage categories, so setting it shows as drift on the next plan."
  }
}

run "ADLS_STD_015_tenant_boundary" {
  command = plan
  assert {
    condition     = !azurerm_storage_account.this.cross_tenant_replication_enabled
    error_message = "Refuse cross-tenant replication."
  }
}

run "ADLS_STD_019_directory_namespace" {
  command = plan
  assert {
    condition     = azurerm_storage_account.this.is_hns_enabled && !azurerm_storage_account.this.blob_properties[0].versioning_enabled && azurerm_storage_account.this.account_kind == "StorageV2"
    error_message = "Enable hierarchical namespace without unsupported blob versioning."
  }
}

run "ADLS_STD_021_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_storage_account.this.tags == var.tags && alltrue([for e in azurerm_private_endpoint.service : e.tags == var.tags])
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

run "refuse_blob_zone_id" {
  command = plan
  variables { blob_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.blob_zone_id]
}

run "refuse_dfs_zone_id" {
  command = plan
  variables { dfs_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.dfs_zone_id]
}

run "refuse_log_analytics_workspace_id" {
  command = plan
  variables { log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.log_analytics_workspace_id]
}

run "refuse_recovery_decision_ref" {
  command = plan
  variables { recovery_decision_ref = " " }
  expect_failures = [var.recovery_decision_ref]
}

run "refuse_recovery_test_ref" {
  command = plan
  variables { recovery_test_ref = " " }
  expect_failures = [var.recovery_test_ref]
}
