output "size_gib" {
  description = "Provisioned empty disk capacity in GiB."
  value       = module.service.size_gib
}

output "media" {
  description = "Selected storage and redundancy."
  value       = module.service.media
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
