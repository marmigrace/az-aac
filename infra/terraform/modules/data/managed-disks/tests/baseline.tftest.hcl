mock_provider "azurerm" {
}

variables {
  name                = "dataexample"
  resource_group_name = "rg-example"
  location            = "example"
  tags                = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  size_gib            = 128
}

run "MDISK_STD_001_deny_disk_export" {
  command = plan
  assert {
    condition     = azurerm_managed_disk.this.network_access_policy == "DenyAll" && !azurerm_managed_disk.this.public_network_access_enabled
    error_message = "Deny network transfers, including export to a public destination."
  }
}

run "MDISK_STD_006_zone_redundant_media" {
  command = plan
  assert {
    condition     = azurerm_managed_disk.this.storage_account_type == "Premium_ZRS"
    error_message = "Keep the data disk on zone-redundant storage."
  }
}

run "empty_disk_size" {
  command = plan
  assert {
    condition     = azurerm_managed_disk.this.create_option == "Empty" && azurerm_managed_disk.this.disk_size_gb == 128
    error_message = "Provision only the requested empty disk."
  }
}

run "MDISK_STD_017_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_managed_disk.this.tags == var.tags
    error_message = "Tag all resources in scope with the agreed allocation and classification."
  }
}

run "refuse_duplicate_tag_key" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal", OWNER = "other" } }
  expect_failures = [var.tags]
}

run "refuse_fractional_capacity" {
  command = plan
  variables { size_gib = 4.5 }
  expect_failures = [var.size_gib]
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

run "refuse_size_gib" {
  command = plan
  variables { size_gib = 32768 }
  expect_failures = [var.size_gib]
}

run "minimum_capacity" {
  command = plan
  variables { size_gib = 4 }
  assert {
    condition     = azurerm_managed_disk.this.disk_size_gb == 4
    error_message = "Preserve the minimum profile capacity."
  }
}
