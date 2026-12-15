output "audit_diagnostic_setting_id" {
  description = "Server audit export identifier."
  value       = azurerm_monitor_diagnostic_setting.audit.id
}

output "audit_policy_id" {
  description = "Logical server audit policy identifier."
  value       = azurerm_mssql_server_extended_auditing_policy.this.id
}

output "database_diagnostic_setting_id" {
  description = "Database performance export identifier."
  value       = azurerm_monitor_diagnostic_setting.database.id
}

output "database_id" {
  description = "User database resource ID."
  value       = azurerm_mssql_database.this.id
}

output "database_name" {
  description = "Name of the user database."
  value       = azurerm_mssql_database.this.name
}

output "lock_id" {
  description = "Deletion lock identifier."
  value       = azurerm_management_lock.this.id
}

output "private_endpoint_id" {
  description = "Workload private endpoint ID for connection checks."
  value       = azurerm_private_endpoint.this.id
}

output "server_fqdn" {
  description = "Server host name to use with encryption and certificate checks."
  value       = azurerm_mssql_server.this.fully_qualified_domain_name
}

output "server_id" {
  description = "Logical server resource ID."
  value       = azurerm_mssql_server.this.id
}
