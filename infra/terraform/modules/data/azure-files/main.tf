# This account belongs to one classic SMB share. No Blob resources are managed.
resource "azurerm_storage_account" "this" {
  name                             = var.name
  resource_group_name              = var.resource_group_name
  location                         = var.location
  tags                             = var.tags
  account_kind                     = "StorageV2"
  account_tier                     = "Standard"
  account_replication_type         = "ZRS"
  public_network_access_enabled    = false
  shared_access_key_enabled        = false
  default_to_oauth_authentication  = true
  allow_nested_items_to_be_public  = false
  cross_tenant_replication_enabled = false
  https_traffic_only_enabled       = true
  min_tls_version                  = "TLS1_2"

  network_rules {
    default_action             = "Deny"
    bypass                     = ["None"]
    ip_rules                   = []
    virtual_network_subnet_ids = []
  }

  azure_files_authentication {
    directory_type                 = "AADDS"
    default_share_level_permission = "None"
  }

  share_properties {
    retention_policy {
      days = var.share_delete_retention_days
    }
    smb {
      versions                        = ["SMB3.1.1"]
      authentication_types            = ["Kerberos"]
      kerberos_ticket_encryption_type = ["AES-256"]
      channel_encryption_type         = ["AES-128-GCM", "AES-256-GCM"]
    }
  }
}

# The ID selects the Resource Manager path in AzureRM 4.81.0.
resource "azurerm_storage_share" "this" {
  name               = var.share_name
  storage_account_id = azurerm_storage_account.this.id
  quota              = var.quota_gib
  enabled_protocol   = "SMB"
  access_tier        = "TransactionOptimized"
}

resource "azurerm_private_endpoint" "file" {
  name                = var.private_endpoint_name
  resource_group_name = var.resource_group_name
  location            = var.location
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "psc-${var.name}"
    private_connection_resource_id = azurerm_storage_account.this.id
    subresource_names              = ["file"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "file"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}

# Leave log_analytics_destination_type unset. Azure does not keep Dedicated for the Storage categories,
# so setting it shows as drift on every plan.
resource "azurerm_monitor_diagnostic_setting" "file" {
  name                       = "file-logs"
  target_resource_id         = "${azurerm_storage_account.this.id}/fileServices/default"
  log_analytics_workspace_id = var.log_analytics_workspace_id
  dynamic "enabled_log" {
    for_each = toset(["StorageRead", "StorageWrite", "StorageDelete"])
    content {
      category = enabled_log.value
    }
  }
}

# Remove this lock first during approved teardown. It does not stop SMB deletes.
resource "azurerm_management_lock" "account" {
  name       = "lock-${var.name}"
  scope      = azurerm_storage_account.this.id
  lock_level = "CanNotDelete"
  depends_on = [azurerm_storage_share.this, azurerm_monitor_diagnostic_setting.file, azurerm_private_endpoint.file]
}
