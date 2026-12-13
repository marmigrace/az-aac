output "id" {
  description = "Azure Resource Manager ID of the VM, for separate backup protection."
  value       = module.vm.id
}

output "image_urn" {
  description = "Publisher, offer, SKU and pinned image version from the model."
  value       = module.vm.image_urn
}

output "location" {
  description = "Region to compare with the vault location."
  value       = module.vm.location
}

output "zone" {
  description = "Logical zone of this VM."
  value       = module.vm.zone
}
