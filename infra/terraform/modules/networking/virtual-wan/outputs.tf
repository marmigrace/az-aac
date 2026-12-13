output "id" {
  description = "WAN ID."
  value       = azurerm_virtual_wan.this.id
}

output "hub_id" {
  description = "Regional hub ID for later connection review."
  value       = azurerm_virtual_hub.this.id
}

output "hub_prefix" {
  description = "Reserved hub address space."
  value       = azurerm_virtual_hub.this.address_prefix
}
