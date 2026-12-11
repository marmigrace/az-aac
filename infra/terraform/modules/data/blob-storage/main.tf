terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
}

# Written with azurerm, not the Azure Verified Module
# Azure/avm-res-storage-storageaccount/azurerm 0.11.0. That module declares the
# account with azapi_resource, so a plan test cannot read the account settings
# and the policy checks cannot match an azurerm_storage_account. It also has no
# input for Defender for Storage.
resource "azurerm_storage_account" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags

  account_kind             = "StorageV2"
  account_tier             = "Standard"
  account_replication_type = var.account_replication_type

  # BLOB-STD-001: no public path. Clients reach the account through the private endpoint.
  public_network_access_enabled = false
  network_rules {
    default_action = "Deny"
    bypass         = var.trusted_service_access_enabled ? ["AzureServices"] : ["None"]
  }

  # BLOB-STD-002: Microsoft Entra ID only, no anonymous access.
  shared_access_key_enabled       = false
  allow_nested_items_to_be_public = false
  default_to_oauth_authentication = true

  # BLOB-STD-003
  https_traffic_only_enabled = true
  min_tls_version            = "TLS1_2"

  # BLOB-STD-009
  cross_tenant_replication_enabled = false

  blob_properties {
    # BLOB-STD-010: the lifecycle rule below deletes old versions.
    versioning_enabled = true

    # BLOB-STD-005
    delete_retention_policy {
      days = var.soft_delete_retention_days
    }
    container_delete_retention_policy {
      days = var.soft_delete_retention_days
    }
  }
}

resource "azurerm_private_endpoint" "blob" {
  name                = "pep-${var.name}"
  resource_group_name = var.resource_group_name
  location            = var.location
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "psc-${var.name}"
    private_connection_resource_id = azurerm_storage_account.this.id
    subresource_names              = ["blob"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}

# BLOB-STD-006
resource "azurerm_management_lock" "this" {
  count = var.lock == null ? 0 : 1

  name       = coalesce(try(var.lock.name, null), "lock-${var.name}")
  scope      = azurerm_storage_account.this.id
  lock_level = "CanNotDelete"
  notes      = "BLOB-STD-006: protects the storage account from accidental deletion."
}

# BLOB-STD-007: the destination is an input. A module must not call the sibling
# diagnostic-setting module, so this module writes the setting itself.
resource "azurerm_monitor_diagnostic_setting" "blob" {
  name                       = var.diagnostic_setting_name
  target_resource_id         = "${azurerm_storage_account.this.id}/blobServices/default"
  log_analytics_workspace_id = var.log_analytics_workspace_id

  dynamic "enabled_log" {
    for_each = toset(["StorageRead", "StorageWrite", "StorageDelete"])
    content {
      category = enabled_log.value
    }
  }
}

# BLOB-STD-010: delete old versions so they do not build up cost.
resource "azurerm_storage_management_policy" "this" {
  storage_account_id = azurerm_storage_account.this.id

  rule {
    name    = "delete-old-versions"
    enabled = true
    filters {
      blob_types = ["blockBlob"]
    }
    actions {
      version {
        delete_after_days_since_creation = var.version_retention_days
      }
    }
  }
}

# BLOB-STD-011
resource "azurerm_security_center_storage_defender" "this" {
  count = var.defender_for_storage_enabled ? 1 : 0

  storage_account_id = azurerm_storage_account.this.id
}
