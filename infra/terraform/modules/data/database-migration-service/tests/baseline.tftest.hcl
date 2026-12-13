mock_provider "azurerm" {
}

variables {
  name                = "dataexample"
  resource_group_name = "rg-example"
  location            = "example"
  tags                = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  rehearsal_ref       = "change-example-23"
}

run "isolated_migration_scope" {
  command = plan
  assert {
    condition     = azurerm_database_migration_service.this.subnet_id == var.subnet_id && azurerm_database_migration_service.this.sku_name == "Premium_4vCores"
    error_message = "Use the dedicated migration subnet and rehearsed Premium service size."
  }
}

run "DMS_STD_018_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_database_migration_service.this.tags == var.tags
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

run "refuse_rehearsal_ref" {
  command = plan
  variables { rehearsal_ref = " " }
  expect_failures = [var.rehearsal_ref]
}
