resource "azurerm_storage_account" "this" {
  name                             = var.name
  resource_group_name              = var.resource_group_name
  location                         = var.location
  tags                             = var.tags
  account_kind                     = "StorageV2"
  account_tier                     = "Standard"
  account_replication_type         = "ZRS"
  is_hns_enabled                   = true
  public_network_access_enabled    = false
  shared_access_key_enabled        = false
  default_to_oauth_authentication  = true
  allow_nested_items_to_be_public  = false
  cross_tenant_replication_enabled = false
  https_traffic_only_enabled       = true
  min_tls_version                  = "TLS1_2"
  local_user_enabled               = false
  network_rules {
    default_action             = "Deny"
    bypass                     = ["None"]
    ip_rules                   = []
    virtual_network_subnet_ids = []
  }
  blob_properties {
    versioning_enabled = false
    container_delete_retention_policy {
      days = 14
    }
    delete_retention_policy {
      days = 14
    }
  }
}

resource "azurerm_private_endpoint" "service" {
  for_each            = { blob = var.blob_zone_id, dfs = var.dfs_zone_id }
  name                = "pep-${var.name}-${each.key}"
  resource_group_name = var.resource_group_name
  location            = var.location
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags
  private_service_connection {
    name                           = "psc-${var.name}-${each.key}"
    private_connection_resource_id = azurerm_storage_account.this.id
    subresource_names              = [each.key]
    is_manual_connection           = false
  }
  private_dns_zone_group {
    name                 = each.key
    private_dns_zone_ids = [each.value]
  }
}

# Leave log_analytics_destination_type unset. Azure does not keep Dedicated for the Storage categories,
# so setting it shows as drift on every plan.
resource "azurerm_monitor_diagnostic_setting" "blob" {
  name                       = "lake-operations"
  target_resource_id         = "${azurerm_storage_account.this.id}/blobServices/default"
  log_analytics_workspace_id = var.log_analytics_workspace_id
  dynamic "enabled_log" {
    for_each = toset(["StorageRead", "StorageWrite", "StorageDelete"])
    content {
      category = enabled_log.value
    }
  }
}

resource "azurerm_management_lock" "protect" {
  name       = "lock-${var.name}"
  scope      = azurerm_storage_account.this.id
  lock_level = "CanNotDelete"
  depends_on = [azurerm_private_endpoint.service, azurerm_monitor_diagnostic_setting.blob]
}
