output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "lab_name" {
  description = "Lab affected by this schedule."
  value       = module.service.lab_name
}

output "shutdown_utc" {
  description = "Planned shutdown time in UTC."
  value       = module.service.shutdown_utc
}

output "managed_lab" {
  description = "Managed lab, network, VM and configured limits, or null for an existing lab."
  value       = module.service.managed_lab
}
