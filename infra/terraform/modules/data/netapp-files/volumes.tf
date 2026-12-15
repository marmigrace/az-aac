locals {
  subnet_path = split("/", try(var.volume_profile.subnet_id, ""))
  volumes     = var.volume_profile == null ? {} : var.volume_profile.volumes
}

# Use input names directly so the second phase requires an existing account.
data "azurerm_netapp_account" "prepared" {
  count               = var.volume_profile == null ? 0 : 1
  name                = var.name
  resource_group_name = var.resource_group_name
}

data "azurerm_subnet" "delegated" {
  count                = var.volume_profile == null ? 0 : 1
  resource_group_name  = local.subnet_path[4]
  virtual_network_name = local.subnet_path[8]
  name                 = local.subnet_path[10]

  lifecycle {
    postcondition {
      condition     = lower(self.id) == lower(var.volume_profile.subnet_id) && try(length(self.network_security_group_id) > 0, false)
      error_message = "The selected subnet must exist in this subscription and have a network security group. Verify delegation and effective rules separately."
    }
  }
}

resource "azurerm_netapp_backup_vault" "protected" {
  count               = var.volume_profile == null ? 0 : 1
  name                = "${var.name}vault"
  account_name        = azurerm_netapp_account.this.name
  location            = var.location
  resource_group_name = var.resource_group_name
  tags                = var.tags
  lifecycle {
    prevent_destroy = true
  }
}

resource "azurerm_netapp_backup_policy" "daily" {
  count                   = var.volume_profile == null ? 0 : 1
  name                    = "${var.name}daily"
  account_name            = azurerm_netapp_account.this.name
  location                = var.location
  resource_group_name     = var.resource_group_name
  enabled                 = true
  daily_backups_to_keep   = var.volume_profile.daily_backups
  weekly_backups_to_keep  = 0
  monthly_backups_to_keep = 0
  tags                    = var.tags
}

resource "azurerm_netapp_volume" "protected" {
  for_each                   = local.volumes
  name                       = each.key
  volume_path                = each.key
  location                   = var.location
  resource_group_name        = var.resource_group_name
  account_name               = azurerm_netapp_account.this.name
  pool_name                  = azurerm_netapp_pool.capacity.name
  service_level              = azurerm_netapp_pool.capacity.service_level
  storage_quota_in_gb        = each.value.quota_gib
  subnet_id                  = data.azurerm_subnet.delegated[0].id
  network_features           = "Standard"
  protocols                  = ["NFSv4.1"]
  security_style             = "unix"
  kerberos_enabled           = true
  snapshot_directory_visible = false
  tags                       = var.tags

  export_policy_rule {
    rule_index                     = 1
    protocol                       = ["NFSv4.1"]
    allowed_clients                = each.value.client_hosts
    root_access_enabled            = false
    unix_read_only                 = false
    unix_read_write                = false
    kerberos_5p_read_only_enabled  = !each.value.writable
    kerberos_5p_read_write_enabled = each.value.writable
  }

  data_protection_backup_policy {
    backup_vault_id  = azurerm_netapp_backup_vault.protected[0].id
    backup_policy_id = azurerm_netapp_backup_policy.daily[0].id
    policy_enabled   = true
  }

  lifecycle {
    prevent_destroy = true
    precondition {
      condition     = lower(data.azurerm_netapp_account.prepared[0].location) == var.location
      error_message = "Prepare the existing account in the selected region before adding volumes."
    }
  }
}
