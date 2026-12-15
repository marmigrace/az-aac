mock_provider "azurerm" {
}

variables {
  tags               = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  virtual_machine_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Compute/virtualMachines/vm-example"
  licence_review_ref = "change-example-23"
}

run "private_registration" {
  command = plan
  assert {
    condition     = azurerm_mssql_virtual_machine.this[0].virtual_machine_id == var.virtual_machine_id && azurerm_mssql_virtual_machine.this[0].sql_connectivity_type == "PRIVATE" && azurerm_mssql_virtual_machine.this[0].sql_connectivity_port == 1433
    error_message = "Register the nominated VM with the private SQL profile."
  }
}

run "pay_as_you_go" {
  command = plan
  assert {
    condition     = azurerm_mssql_virtual_machine.this[0].sql_license_type == "PAYG" && !azurerm_mssql_virtual_machine.this[0].r_services_enabled
    error_message = "Keep pay-as-you-go billing and leave R services disabled."
  }
}

run "DBVM_STD_020_require_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_mssql_virtual_machine.this[0].tags == var.tags
    error_message = "Tag all resources in scope with the agreed allocation and classification."
  }
}

run "refuse_duplicate_tag_key" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal", OWNER = "other" } }
  expect_failures = [var.tags]
}

run "refuse_tags" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = " " } }
  expect_failures = [var.tags]
}

run "refuse_virtual_machine_id" {
  command = plan
  variables { virtual_machine_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.virtual_machine_id]
}

run "refuse_licence_review_ref" {
  command = plan
  variables { licence_review_ref = " " }
  expect_failures = [var.licence_review_ref]
}
