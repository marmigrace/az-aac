module "this" {
  source = "../../modules/management/network-watcher"

  name                        = var.name
  resource_group_name         = var.resource_group_name
  location                    = var.location
  tags                        = var.tags
  network_watcher_name        = var.network_watcher_name
  virtual_network_id          = var.virtual_network_id
  storage_account_id          = var.storage_account_id
  dedicated_storage_confirmed = var.dedicated_storage_confirmed
  retention_days              = var.retention_days
}
