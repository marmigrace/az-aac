output "id" {
  description = "Azure Resource Manager ID of the container group, never a protection source VM."
  value       = azurerm_container_group.this.id
}

output "image" {
  description = "Pinned job image reference."
  value       = azurerm_container_group.this.container[0].image
}
