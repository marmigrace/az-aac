output "audit_diagnostic_setting_id" {
  description = "Server audit export identifier."
  value       = module.azure_sql.audit_diagnostic_setting_id
}

output "audit_policy_id" {
  description = "Logical server audit policy identifier."
  value       = module.azure_sql.audit_policy_id
}

output "database_diagnostic_setting_id" {
  description = "Database performance export identifier."
  value       = module.azure_sql.database_diagnostic_setting_id
}

output "database_id" {
  description = "User database resource ID."
  value       = module.azure_sql.database_id
}

output "database_name" {
  description = "Name of the user database."
  value       = module.azure_sql.database_name
}

output "lock_id" {
  description = "Deletion lock identifier."
  value       = module.azure_sql.lock_id
}

output "private_endpoint_id" {
  description = "Workload private endpoint ID for connection checks."
  value       = module.azure_sql.private_endpoint_id
}

output "server_fqdn" {
  description = "Server host name to use with encryption and certificate checks."
  value       = module.azure_sql.server_fqdn
}

output "server_id" {
  description = "Logical server resource ID."
  value       = module.azure_sql.server_id
}
