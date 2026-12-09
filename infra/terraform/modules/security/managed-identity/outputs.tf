output "id" {
  description = "Resource ID of the identity. Pass it to the host that uses the identity."
  value       = azurerm_user_assigned_identity.this.id
}

output "principal_id" {
  description = "Principal ID. Role assignments name it, and a recreated identity gets a new one. Keep it in a record outside the identity (MI-STD-009)."
  value       = azurerm_user_assigned_identity.this.principal_id
}

output "client_id" {
  description = "Client ID, which a workload gives when it asks for a token as this identity."
  value       = azurerm_user_assigned_identity.this.client_id
}

output "tenant_id" {
  description = "Microsoft Entra tenant of the identity."
  value       = azurerm_user_assigned_identity.this.tenant_id
}

output "name" {
  description = "Identity name."
  value       = azurerm_user_assigned_identity.this.name
}
