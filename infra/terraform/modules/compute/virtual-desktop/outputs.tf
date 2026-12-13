output "application_group_id" {
  description = "Desktop application group for separate entitlement review."
  value       = azurerm_virtual_desktop_application_group.this.id
}

output "association_id" {
  description = "Association between the workspace and desktop application group."
  value       = azurerm_virtual_desktop_workspace_application_group_association.this.id
}

output "host_handover" {
  description = "Expected host inventory, subnet and nominal capacity. Registration remains external."
  value = {
    host_pool_name          = azurerm_virtual_desktop_host_pool.this.name
    host_subnet_id          = var.host_subnet_id
    session_host_ids        = var.session_host_ids
    required_sessions       = var.required_sessions
    sessions_after_one_loss = (length(var.session_host_ids) - 1) * azurerm_virtual_desktop_host_pool.this.maximum_sessions_allowed
  }
}

output "host_pool_id" {
  description = "Pooled host resource ID for the network and registration teams."
  value       = azurerm_virtual_desktop_host_pool.this.id
}

output "workspace_id" {
  description = "Workspace resource ID for the private feed endpoint."
  value       = azurerm_virtual_desktop_workspace.this.id
}
