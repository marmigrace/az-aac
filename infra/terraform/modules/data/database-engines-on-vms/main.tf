resource "azurerm_mssql_virtual_machine" "this" {
  tags                  = var.tags
  virtual_machine_id    = var.virtual_machine_id
  sql_license_type      = "PAYG"
  sql_connectivity_type = "PRIVATE"
  sql_connectivity_port = 1433
  r_services_enabled    = false
}
