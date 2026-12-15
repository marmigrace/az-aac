output "id" {
  description = "Host ID."
  value       = azurerm_bastion_host.this.id
}

output "sku" {
  description = "Host tier."
  value       = azurerm_bastion_host.this.sku
}

output "subnet_id" {
  description = "Subnet used by the host."
  value       = azurerm_bastion_host.this.ip_configuration[0].subnet_id
}
