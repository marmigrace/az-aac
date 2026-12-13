output "retention_days" {
  description = "Selected recovery window in days."
  value       = module.service.retention_days
}

output "engine" {
  description = "MySQL engine version."
  value       = module.service.engine
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}
