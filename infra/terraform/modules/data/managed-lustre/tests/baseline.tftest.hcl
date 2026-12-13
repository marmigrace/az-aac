mock_provider "azurerm" {
}

variables {
  name                  = "dataexample"
  resource_group_name   = "rg-example"
  location              = "example"
  tags                  = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  subnet_id             = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  zone                  = "2"
  maintenance_start_utc = "22:00"
}

run "AMLFS_STD_004_squash_every_root" {
  command = plan
  assert {
    condition     = azurerm_managed_lustre_file_system.this.root_squash[0].mode == "RootOnly" && azurerm_managed_lustre_file_system.this.root_squash[0].squash_uid == 65534 && azurerm_managed_lustre_file_system.this.root_squash[0].squash_gid == 65534 && azurerm_managed_lustre_file_system.this.root_squash[0].no_squash_nids == ""
    error_message = "Map client root to the unprivileged identifiers with no exclusions."
  }
}

run "scratch_only" {
  command = plan
  assert {
    condition     = azurerm_managed_lustre_file_system.this.sku_name == "AMLFS-Durable-Premium-250" && azurerm_managed_lustre_file_system.this.storage_capacity_in_tb == 8 && one(azurerm_managed_lustre_file_system.this.zones) == var.zone && azurerm_managed_lustre_file_system.this.subnet_id == var.subnet_id && length(azurerm_managed_lustre_file_system.this.hsm_setting) == 0
    error_message = "Use 8 TiB on the isolated subnet and leave Blob integration off."
  }
}

run "service_window" {
  command = plan
  assert {
    condition     = azurerm_managed_lustre_file_system.this.maintenance_window[0].day_of_week == "Sunday" && azurerm_managed_lustre_file_system.this.maintenance_window[0].time_of_day_in_utc == "22:00"
    error_message = "Keep the approved Sunday start time in UTC."
  }
}

run "AMLFS_STD_015_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_managed_lustre_file_system.this.tags == var.tags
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

run "refuse_subnet_id" {
  command = plan
  variables { subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.subnet_id]
}

run "refuse_zone" {
  command = plan
  variables { zone = "4" }
  expect_failures = [var.zone]
}

run "refuse_maintenance_start_utc" {
  command = plan
  variables { maintenance_start_utc = "24:00" }
  expect_failures = [var.maintenance_start_utc]
}
