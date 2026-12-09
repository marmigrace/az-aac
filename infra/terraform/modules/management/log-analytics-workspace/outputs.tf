output "application_insights_id" {
  description = "Resource ID of the optional Application Insights component, or null."
  value       = one(azurerm_application_insights.this[*].id)
}

output "table_settings" {
  description = "Plan and retention the module asks for on each table, by key."
  value = {
    for key, table in var.tables : key => {
      name                    = table.name
      plan                    = table.plan
      retention_in_days       = table.retention_in_days
      total_retention_in_days = table.total_retention_in_days
    }
  }
}

output "diagnostic_setting_keys" {
  description = "Keys of the diagnostic settings the module asks for on the workspace itself."
  value       = toset(keys(var.diagnostic_settings))
}

output "lock_level" {
  description = "Level of the lock the module asks for, or null when the caller turned it off."
  value       = var.lock == null ? null : var.lock.kind
}

output "id" {
  description = "Workspace resource ID. Pass it as workspace_resource_id in another module's diagnostic_settings."
  value       = module.workspace.resource_id
}

output "name" {
  description = "Workspace name."
  value       = module.workspace.name
}

output "workspace_id" {
  description = "Workspace customer ID (a GUID), not the resource ID. Agents and data collection use it."
  value       = nonsensitive(module.workspace.resource.workspace_id)
}

output "daily_quota_gb" {
  description = "Read back from Azure after apply: the daily cap in GB, or -1 when no cap is set."
  value       = nonsensitive(module.workspace.resource.daily_quota_gb)
}

output "retention_in_days" {
  description = "Read back from Azure after apply: the workspace default retention."
  value       = nonsensitive(module.workspace.resource.retention_in_days)
}

output "resource_only_permissions_allowed" {
  description = "Read back from Azure after apply: false means the access control mode requires workspace permissions."
  value       = nonsensitive(module.workspace.resource.allow_resource_only_permissions)
}

output "local_authentication_disabled" {
  description = "Read back from Azure after apply: true when shared keys cannot authenticate."
  value       = nonsensitive(module.workspace.resource.local_authentication_disabled)
}

output "public_network_access_for_ingestion" {
  description = "Read back from Azure after apply: Enabled or Disabled."
  value       = nonsensitive(module.workspace.resource.internet_ingestion_enabled) ? "Enabled" : "Disabled"
}

output "public_network_access_for_query" {
  description = "Read back from Azure after apply: Enabled, Disabled or SecuredByPerimeter."
  value       = nonsensitive(module.workspace.resource.internet_query_enabled) ? "Enabled" : "Disabled"
}
