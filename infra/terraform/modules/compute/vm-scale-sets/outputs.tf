output "id" {
  description = "Azure Resource Manager ID of the scale set, never a protection source VM."
  value       = azurerm_orchestrated_virtual_machine_scale_set.this.id
}

output "image_urn" {
  description = "Publisher, offer, SKU and pinned image version from the model."
  value = join(":", [
    azurerm_orchestrated_virtual_machine_scale_set.this.source_image_reference[0].publisher,
    azurerm_orchestrated_virtual_machine_scale_set.this.source_image_reference[0].offer,
    azurerm_orchestrated_virtual_machine_scale_set.this.source_image_reference[0].sku,
    azurerm_orchestrated_virtual_machine_scale_set.this.source_image_reference[0].version,
  ])
}

output "instances" {
  description = "Requested instance count. Verify effective capacity separately."
  value       = azurerm_orchestrated_virtual_machine_scale_set.this.instances
}
