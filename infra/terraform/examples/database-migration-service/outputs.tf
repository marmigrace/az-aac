output "subnet_id" {
  description = "Selected migration network attachment."
  value       = module.service.subnet_id
}

output "sku" {
  description = "Provisioned service tier."
  value       = module.service.sku
}

output "rehearsal_ref" {
  description = "Reference to the source and target compatibility rehearsal."
  value       = module.service.rehearsal_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
