output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "lab_name" {
  description = "Existing lab affected by this schedule."
  value       = module.service.lab_name
}

output "shutdown_utc" {
  description = "Planned shutdown time in UTC."
  value       = module.service.shutdown_utc
}
