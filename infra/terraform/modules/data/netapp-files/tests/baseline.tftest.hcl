mock_provider "azurerm" {
}

variables {
  name                = "dataexample"
  resource_group_name = "rg-example"
  location            = "example"
  tags                = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  pool_name           = "poolexample"
  pool_size_tib       = 4
}

run "account_pool_binding" {
  command = plan
  assert {
    condition     = azurerm_netapp_pool.capacity.account_name == azurerm_netapp_account.this.name && azurerm_netapp_pool.capacity.service_level == "Premium" && azurerm_netapp_pool.capacity.size_in_tb == 4
    error_message = "Keep the Premium pool inside this account at the minimum profile size."
  }
}

run "auto_qos" {
  command = plan
  assert {
    condition     = azurerm_netapp_pool.capacity.qos_type == "Auto" && azurerm_netapp_pool.capacity.encryption_type == "Single"
    error_message = "Use automatic quality of service and single encryption."
  }
}

run "ANF_STD_014_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_netapp_account.this.tags == var.tags && azurerm_netapp_pool.capacity.tags == var.tags
    error_message = "Tag all resources in scope with the agreed allocation and classification."
  }
}

run "refuse_duplicate_tag_key" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal", OWNER = "other" } }
  expect_failures = [var.tags]
}

run "refuse_undersized_pool" {
  command = plan
  variables { pool_size_tib = 3 }
  expect_failures = [var.pool_size_tib]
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

run "refuse_pool_name" {
  command = plan
  variables { pool_name = "invalid name" }
  expect_failures = [var.pool_name]
}

run "refuse_pool_size_tib" {
  command = plan
  variables { pool_size_tib = 2049 }
  expect_failures = [var.pool_size_tib]
}
