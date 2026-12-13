resource "azurerm_managed_lustre_file_system" "this" {
  name                   = var.name
  resource_group_name    = var.resource_group_name
  location               = var.location
  tags                   = var.tags
  sku_name               = "AMLFS-Durable-Premium-250"
  storage_capacity_in_tb = 8
  subnet_id              = var.subnet_id
  zones                  = [var.zone]
  maintenance_window {
    day_of_week        = "Sunday"
    time_of_day_in_utc = var.maintenance_start_utc
  }
  root_squash {
    mode           = "RootOnly"
    squash_uid     = 65534
    squash_gid     = 65534
    no_squash_nids = ""
  }
}
