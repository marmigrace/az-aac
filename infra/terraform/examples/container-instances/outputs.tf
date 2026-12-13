output "id" {
  description = "Azure Resource Manager ID of the container group, never a protection source VM."
  value       = module.job.id
}

output "image" {
  description = "Pinned job image reference."
  value       = module.job.image
}
