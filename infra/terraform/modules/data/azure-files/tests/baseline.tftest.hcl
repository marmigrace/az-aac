# Synthetic identifiers only. All runs plan against the mock provider.
mock_provider "azurerm" {
  override_during = plan

  # A mock fills an unset optional value with a placeholder, so a test can tell "unset" from "Dedicated".
  mock_resource "azurerm_monitor_diagnostic_setting" {
    defaults = { log_analytics_destination_type = "unset" }
  }
  mock_resource "azurerm_storage_account" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/stexamplefiles"
    }
  }
}

variables {
  resource_group_name         = "rg-example"
  location                    = "example"
  log_analytics_workspace_id  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-example"
  tags                        = { cost_centre = "shared", environment = "test", owner = "platform", data_classification = "internal" }
  private_endpoint_subnet_id  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  name                        = "stexamplefiles"
  private_endpoint_name       = "pep-example-file"
  private_dns_zone_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.file.core.windows.net"
  share_name                  = "team-files"
  quota_gib                   = 32
  share_delete_retention_days = 7
}

run "AFS_STD_001_private_only" {
  command = plan
  assert {
    condition = (!azurerm_storage_account.this.public_network_access_enabled &&
      azurerm_storage_account.this.network_rules[0].default_action == "Deny" &&
      one(azurerm_storage_account.this.network_rules[0].bypass) == "None" &&
      length(azurerm_storage_account.this.network_rules[0].ip_rules) == 0 &&
      length(azurerm_storage_account.this.network_rules[0].virtual_network_subnet_ids) == 0 &&
    !azurerm_storage_account.this.allow_nested_items_to_be_public)
    error_message = "Deny public access and bypass."
  }
}

run "AFS_STD_002_file_endpoint" {
  command = plan
  assert {
    condition = (azurerm_private_endpoint.file.private_service_connection[0].private_connection_resource_id == azurerm_storage_account.this.id &&
      azurerm_private_endpoint.file.subnet_id == var.private_endpoint_subnet_id &&
      one(azurerm_private_endpoint.file.private_service_connection[0].subresource_names) == "file" &&
      one(azurerm_private_endpoint.file.private_dns_zone_group[0].private_dns_zone_ids) == var.private_dns_zone_id &&
    !azurerm_private_endpoint.file.private_service_connection[0].is_manual_connection)
    error_message = "Use the file service and its matching zone."
  }
}

run "AFS_STD_002_wrong_zone" {
  command = plan
  variables { private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net" }
  expect_failures = [var.private_dns_zone_id]
}

run "AFS_STD_004_kerberos_only" {
  command = plan
  assert {
    condition = (azurerm_storage_account.this.azure_files_authentication[0].directory_type == "AADDS" &&
      azurerm_storage_account.this.azure_files_authentication[0].default_share_level_permission == "None" &&
      !azurerm_storage_account.this.shared_access_key_enabled &&
      one(azurerm_storage_account.this.share_properties[0].smb[0].authentication_types) == "Kerberos" &&
    one(azurerm_storage_account.this.share_properties[0].smb[0].kerberos_ticket_encryption_type) == "AES-256")
    error_message = "Keep Kerberos and explicit grants only."
  }
}

run "AFS_STD_006_encrypted_sessions" {
  command = plan
  assert {
    condition = (azurerm_storage_account.this.https_traffic_only_enabled &&
      azurerm_storage_account.this.min_tls_version == "TLS1_2" &&
      one(azurerm_storage_account.this.share_properties[0].smb[0].versions) == "SMB3.1.1" &&
    azurerm_storage_account.this.share_properties[0].smb[0].channel_encryption_type == toset(["AES-128-GCM", "AES-256-GCM"]))
    error_message = "Keep secure transfer and approved SMB channel ciphers."
  }
}

run "AFS_STD_008_zonal" {
  command = plan
  assert {
    condition = (azurerm_storage_account.this.account_tier == "Standard" &&
      azurerm_storage_account.this.account_kind == "StorageV2" &&
    azurerm_storage_account.this.account_replication_type == "ZRS")
    error_message = "Keep classic Standard ZRS."
  }
}

run "AFS_STD_009_retention_7" {
  command = plan
  variables { share_delete_retention_days = 7 }
  assert {
    condition     = azurerm_storage_account.this.share_properties[0].retention_policy[0].days == 7
    error_message = "Keep the approved share recovery window."
  }
}

run "AFS_STD_009_retention_365" {
  command = plan
  variables { share_delete_retention_days = 365 }
  assert {
    condition     = azurerm_storage_account.this.share_properties[0].retention_policy[0].days == 365
    error_message = "Keep the approved share recovery window."
  }
}

run "AFS_STD_009_short_retention" {
  command = plan
  variables { share_delete_retention_days = 6 }
  expect_failures = [var.share_delete_retention_days]
}

run "AFS_STD_009_long_retention" {
  command = plan
  variables { share_delete_retention_days = 366 }
  expect_failures = [var.share_delete_retention_days]
}

run "AFS_STD_009_account_lock" {
  command = plan
  assert {
    condition = (azurerm_management_lock.account.lock_level == "CanNotDelete" &&
    azurerm_management_lock.account.scope == azurerm_storage_account.this.id)
    error_message = "Protect the storage account against management-plane deletion."
  }
}

run "AFS_STD_014_access_log_source" {
  command = plan
  assert {
    condition = (azurerm_monitor_diagnostic_setting.file.target_resource_id == "${azurerm_storage_account.this.id}/fileServices/default" &&
      azurerm_monitor_diagnostic_setting.file.log_analytics_workspace_id == var.log_analytics_workspace_id &&
    toset([for log in azurerm_monitor_diagnostic_setting.file.enabled_log : log.category]) == toset(["StorageRead", "StorageWrite", "StorageDelete"]))
    error_message = "Emit file service logs. Access change alerts need separate coverage."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.file.log_analytics_destination_type == "unset"
    error_message = "Leave the destination type unset. Azure does not keep Dedicated for Storage categories, so setting it shows as drift on the next plan."
  }
}

run "AFS_STD_016_smb" {
  command = plan
  assert {
    condition = (azurerm_storage_share.this.storage_account_id == azurerm_storage_account.this.id &&
      azurerm_storage_share.this.enabled_protocol == "SMB" &&
    azurerm_storage_share.this.name == var.share_name)
    error_message = "Use one named SMB share."
  }
}

run "AFS_STD_016_invalid_share_name" {
  command = plan
  variables { share_name = "broken--name" }
  expect_failures = [var.share_name]
}

run "AFS_STD_018_quota_1" {
  command = plan
  variables { quota_gib = 1 }
  assert {
    condition     = azurerm_storage_share.this.quota == 1 && azurerm_storage_share.this.access_tier == "TransactionOptimized"
    error_message = "Set the agreed quota on the chosen billing profile."
  }
}

run "AFS_STD_018_quota_5120" {
  command = plan
  variables { quota_gib = 5120 }
  assert {
    condition     = azurerm_storage_share.this.quota == 5120 && azurerm_storage_share.this.access_tier == "TransactionOptimized"
    error_message = "Set the agreed quota on the chosen billing profile."
  }
}

run "AFS_STD_018_reject_empty" {
  command = plan
  variables { quota_gib = 0 }
  expect_failures = [var.quota_gib]
}

run "AFS_STD_018_reject_large" {
  command = plan
  variables { quota_gib = 5121 }
  expect_failures = [var.quota_gib]
}

run "AFS_STD_018_reject_fraction" {
  command = plan
  variables { quota_gib = 1.5 }
  expect_failures = [var.quota_gib]
}

run "AFS_STD_019_tags" {
  command = plan
  assert {
    condition     = azurerm_storage_account.this.tags == var.tags && azurerm_private_endpoint.file.tags == var.tags
    error_message = "Tag the account and file endpoint."
  }
}

run "AFS_STD_019_owner_required" {
  command = plan
  variables { tags = { cost_centre = "shared", environment = "test", owner = " ", data_classification = "internal" } }
  expect_failures = [var.tags]
}
