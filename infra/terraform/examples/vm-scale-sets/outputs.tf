output "id" {
  description = "Azure Resource Manager ID of the scale set, never a protection source VM."
  value       = module.fleet.id
}

output "image_urn" {
  description = "Publisher, offer, SKU and pinned image version from the model."
  value       = module.fleet.image_urn
}

output "instances" {
  description = "Requested instance count. Verify effective capacity separately."
  value       = module.fleet.instances
}
