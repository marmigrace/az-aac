output "licence_type" {
  description = "Requested SQL Server billing model."
  value       = azurerm_mssql_virtual_machine.this.sql_license_type
}

output "connectivity" {
  description = "Requested SQL connectivity profile."
  value       = azurerm_mssql_virtual_machine.this.sql_connectivity_type
}

output "licence_review_ref" {
  description = "Caller reference for the independent licence check."
  value       = var.licence_review_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_mssql_virtual_machine.this.id
}
