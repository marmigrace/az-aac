# Keep the original state address during the transition to optional registration.
moved {
  from = azurerm_mssql_virtual_machine.this
  to   = azurerm_mssql_virtual_machine.this[0]
}

resource "azurerm_mssql_virtual_machine" "this" {
  count                 = var.host == null ? 1 : 0
  tags                  = var.tags
  virtual_machine_id    = var.virtual_machine_id
  sql_license_type      = "PAYG"
  sql_connectivity_type = "PRIVATE"
  sql_connectivity_port = 1433
  r_services_enabled    = false
}
