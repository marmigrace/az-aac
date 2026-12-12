output "id" {
  description = "Azure Resource Manager ID of the VM, for separate backup protection."
  value       = azurerm_linux_virtual_machine.this.id
}

output "image_urn" {
  description = "Publisher, offer, SKU and pinned image version from the model."
  value = join(":", [
    azurerm_linux_virtual_machine.this.source_image_reference[0].publisher,
    azurerm_linux_virtual_machine.this.source_image_reference[0].offer,
    azurerm_linux_virtual_machine.this.source_image_reference[0].sku,
    azurerm_linux_virtual_machine.this.source_image_reference[0].version,
  ])
}

output "location" {
  description = "Region to compare with the vault location."
  value       = azurerm_linux_virtual_machine.this.location
}

output "zone" {
  description = "Logical zone of this VM."
  value       = azurerm_linux_virtual_machine.this.zone
}
