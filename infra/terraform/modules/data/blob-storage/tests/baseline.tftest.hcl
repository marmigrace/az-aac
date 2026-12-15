# IDs are placeholders. Mock providers make no Azure calls.
#
# Runs named BLOB_STD_... use command = apply against mock providers, so the
# planned values of each resource are readable. Nothing is created in Azure.
mock_provider "azurerm" {
  mock_resource "azurerm_storage_account" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Storage/storageAccounts/stexampletest001"
    }
  }
}

variables {
  name                       = "stexampletest001"
  resource_group_name        = "rg-example-test-example-region-001"
  location                   = "example-region"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net"
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "BLOB_STD_001_public_access_off_with_private_endpoint" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.public_network_access_enabled == false
    error_message = "BLOB-STD-001: public network access must be off."
  }
  assert {
    condition     = azurerm_storage_account.this.network_rules[0].default_action == "Deny" && !contains(azurerm_storage_account.this.network_rules[0].bypass, "AzureServices")
    error_message = "BLOB-STD-001: the firewall must deny by default with no trusted-services bypass."
  }
  assert {
    condition     = azurerm_private_endpoint.blob.subnet_id == var.private_endpoint_subnet_id && contains(azurerm_private_endpoint.blob.private_service_connection[0].subresource_names, "blob")
    error_message = "BLOB-STD-001: a private endpoint for the blob service must use the subnet supplied."
  }
  assert {
    condition     = contains(azurerm_private_endpoint.blob.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id)
    error_message = "BLOB-STD-001: the private endpoint must register in the private DNS zone supplied."
  }
}

run "BLOB_STD_001_trusted_service_bypass_follows_exception" {
  command = apply
  variables { trusted_service_access_enabled = true }
  assert {
    condition     = contains(azurerm_storage_account.this.network_rules[0].bypass, "AzureServices")
    error_message = "BLOB-STD-001: an approved exception must be able to turn the trusted-services bypass on."
  }
}

run "BLOB_STD_002_shared_key_and_anonymous_access_off" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.shared_access_key_enabled == false
    error_message = "BLOB-STD-002: Shared Key must be off."
  }
  assert {
    condition     = azurerm_storage_account.this.allow_nested_items_to_be_public == false
    error_message = "BLOB-STD-002: anonymous access must be off."
  }
  assert {
    condition     = azurerm_storage_account.this.default_to_oauth_authentication == true
    error_message = "BLOB-STD-002: the portal must default to Microsoft Entra ID."
  }
}

run "BLOB_STD_003_secure_transfer_and_tls_1_2" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.https_traffic_only_enabled == true
    error_message = "BLOB-STD-003: secure transfer must be required."
  }
  assert {
    condition     = azurerm_storage_account.this.min_tls_version == "TLS1_2"
    error_message = "BLOB-STD-003: minimum TLS must be 1.2."
  }
}

run "BLOB_STD_004_zone_redundant_by_default" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.account_replication_type == "ZRS"
    error_message = "BLOB-STD-004: the default redundancy must be ZRS."
  }
}

run "BLOB_STD_004_gzrs_allowed" {
  command = apply
  variables { account_replication_type = "GZRS" }
  assert {
    condition     = azurerm_storage_account.this.account_replication_type == "GZRS"
    error_message = "BLOB-STD-004: GZRS must be selectable."
  }
}

run "BLOB_STD_004_lrs_rejected" {
  command = plan
  variables { account_replication_type = "LRS" }
  expect_failures = [var.account_replication_type]
}

run "BLOB_STD_005_soft_delete_seven_days" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].delete_retention_policy[0].days == 7
    error_message = "BLOB-STD-005: blob soft delete must keep deleted blobs for 7 days."
  }
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].container_delete_retention_policy[0].days == 7
    error_message = "BLOB-STD-005: container soft delete must keep deleted containers for 7 days."
  }
}

run "BLOB_STD_005_soft_delete_follows_input" {
  command = apply
  variables { soft_delete_retention_days = 30 }
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].delete_retention_policy[0].days == 30 && azurerm_storage_account.this.blob_properties[0].container_delete_retention_policy[0].days == 30
    error_message = "BLOB-STD-005: both retention periods must follow the input."
  }
}

run "BLOB_STD_005_retention_below_seven_rejected" {
  command = plan
  variables { soft_delete_retention_days = 6 }
  expect_failures = [var.soft_delete_retention_days]
}

run "BLOB_STD_006_can_not_delete_lock" {
  command = apply
  assert {
    condition     = length(azurerm_management_lock.this) == 1 && azurerm_management_lock.this[0].lock_level == "CanNotDelete"
    error_message = "BLOB-STD-006: the storage account needs a CanNotDelete lock."
  }
  assert {
    condition     = azurerm_management_lock.this[0].scope == azurerm_storage_account.this.id
    error_message = "BLOB-STD-006: the lock must be on the storage account."
  }
}

run "BLOB_STD_006_read_only_lock_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

run "BLOB_STD_007_blob_logs_to_workspace" {
  command = apply
  assert {
    condition     = azurerm_monitor_diagnostic_setting.blob.target_resource_id == "${azurerm_storage_account.this.id}/blobServices/default"
    error_message = "BLOB-STD-007: the diagnostic setting must target the blob service."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.blob.log_analytics_workspace_id == var.log_analytics_workspace_id
    error_message = "BLOB-STD-007: logs must go to the workspace supplied."
  }
  assert {
    condition     = toset([for log in azurerm_monitor_diagnostic_setting.blob.enabled_log : log.category]) == toset(["StorageRead", "StorageWrite", "StorageDelete"])
    error_message = "BLOB-STD-007: send the read, write and delete logs."
  }
}

run "BLOB_STD_007_workspace_is_required" {
  command = plan
  variables { log_analytics_workspace_id = "not-a-workspace" }
  expect_failures = [var.log_analytics_workspace_id]
}

run "BLOB_STD_008_account_and_private_endpoint_tagged" {
  command = apply
  assert {
    condition     = alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(azurerm_storage_account.this.tags[key])) > 0, false)])
    error_message = "BLOB-STD-008: the account needs non-blank cost_centre, owner, environment and data_classification tags."
  }
  assert {
    condition     = alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(azurerm_private_endpoint.blob.tags[key])) > 0, false)])
    error_message = "BLOB-STD-008: the private endpoint needs the same tags."
  }
}

run "BLOB_STD_008_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "BLOB_STD_009_cross_tenant_replication_off" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.cross_tenant_replication_enabled == false
    error_message = "BLOB-STD-009: cross-tenant object replication must be off."
  }
}

run "BLOB_STD_010_versioning_with_lifecycle_rule" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].versioning_enabled == true
    error_message = "BLOB-STD-010: blob versioning must be on."
  }
  assert {
    condition     = length(azurerm_storage_management_policy.this.rule) == 1 && alltrue([for rule in azurerm_storage_management_policy.this.rule : rule.enabled == true && rule.actions[0].version[0].delete_after_days_since_creation == 90])
    error_message = "BLOB-STD-010: an enabled lifecycle rule must delete versions after 90 days."
  }
  assert {
    condition     = azurerm_storage_management_policy.this.storage_account_id == azurerm_storage_account.this.id
    error_message = "BLOB-STD-010: the lifecycle policy must be on the storage account."
  }
}

run "BLOB_STD_010_version_retention_follows_input" {
  command = apply
  variables { version_retention_days = 30 }
  assert {
    condition     = alltrue([for rule in azurerm_storage_management_policy.this.rule : rule.actions[0].version[0].delete_after_days_since_creation == 30])
    error_message = "BLOB-STD-010: the version retention must follow the input."
  }
}

run "BLOB_STD_011_defender_for_storage_on" {
  command = apply
  assert {
    condition     = length(azurerm_security_center_storage_defender.this) == 1 && azurerm_security_center_storage_defender.this[0].storage_account_id == azurerm_storage_account.this.id
    error_message = "BLOB-STD-011: Defender for Storage must be on for the account."
  }
}

run "BLOB_STD_011_defender_off_for_accepted_non_production_risk" {
  command = apply
  variables { defender_for_storage_enabled = false }
  assert {
    condition     = length(azurerm_security_center_storage_defender.this) == 0 && azurerm_storage_account.this.name == var.name
    error_message = "BLOB-STD-011: the exception must be able to turn Defender off."
  }
}

# Requirements added for traceability. Each run reads the planned resource.

run "BLOB_STD_012_private_endpoint_for_blob_clients" {
  command = apply
  assert {
    condition     = contains(azurerm_private_endpoint.blob.private_service_connection[0].subresource_names, "blob") && azurerm_private_endpoint.blob.private_service_connection[0].private_connection_resource_id == azurerm_storage_account.this.id
    error_message = "BLOB-STD-012: a private endpoint with sub-resource blob must connect to the storage account."
  }
  assert {
    condition     = azurerm_private_endpoint.blob.subnet_id == var.private_endpoint_subnet_id
    error_message = "BLOB-STD-012: the private endpoint must be in the client subnet supplied."
  }
  assert {
    condition     = length(azurerm_private_endpoint.blob.private_dns_zone_group) == 1 && contains(azurerm_private_endpoint.blob.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id)
    error_message = "BLOB-STD-012: the private DNS zone group must be set."
  }
}

run "BLOB_STD_013_anonymous_read_off" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.allow_nested_items_to_be_public == false
    error_message = "BLOB-STD-013: anonymous read access to containers and blobs must be off."
  }
}

run "BLOB_STD_014_minimum_tls_1_2" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.min_tls_version == "TLS1_2"
    error_message = "BLOB-STD-014: the minimum TLS version must be TLS1_2."
  }
}

run "BLOB_STD_015_container_soft_delete_at_least_seven_days" {
  command = apply
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].container_delete_retention_policy[0].days >= 7
    error_message = "BLOB-STD-015: container soft delete must keep containers for at least 7 days."
  }
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].container_delete_retention_policy[0].days <= azurerm_storage_account.this.blob_properties[0].delete_retention_policy[0].days
    error_message = "BLOB-STD-015: container retention must not be longer than blob soft delete retention."
  }
}

run "BLOB_STD_015_container_soft_delete_follows_input" {
  command = apply
  variables { soft_delete_retention_days = 14 }
  assert {
    condition     = azurerm_storage_account.this.blob_properties[0].container_delete_retention_policy[0].days == 14
    error_message = "BLOB-STD-015: container retention must follow the input."
  }
}

run "BLOB_STD_017_lifecycle_rule_deletes_old_versions" {
  command = apply
  assert {
    condition     = azurerm_storage_management_policy.this.storage_account_id == azurerm_storage_account.this.id && length(azurerm_storage_management_policy.this.rule) == 1
    error_message = "BLOB-STD-017: the account needs a management policy with a rule."
  }
  assert {
    condition     = alltrue([for rule in azurerm_storage_management_policy.this.rule : rule.enabled == true && length(rule.actions[0].version) == 1 && rule.actions[0].version[0].delete_after_days_since_creation == 90])
    error_message = "BLOB-STD-017: an enabled rule must delete versions after 90 days."
  }
}

# Input rules.

run "name_with_hyphen_rejected" {
  command = plan
  variables { name = "st-example" }
  expect_failures = [var.name]
}

run "name_too_long_rejected" {
  command = plan
  variables { name = "stexampletestexampleregion001" }
  expect_failures = [var.name]
}
