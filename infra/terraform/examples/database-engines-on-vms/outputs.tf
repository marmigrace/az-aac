output "licence_type" {
  description = "Requested SQL Server billing model."
  value       = module.service.licence_type
}

output "connectivity" {
  description = "Requested SQL connectivity profile."
  value       = module.service.connectivity
}

output "licence_review_ref" {
  description = "Caller reference for the independent licence check."
  value       = module.service.licence_review_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}

output "host_profile" {
  description = "Planned Linux host configuration. Null for an existing Windows registration."
  value       = module.service.host_profile
}
