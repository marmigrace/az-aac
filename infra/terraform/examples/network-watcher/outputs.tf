output "id" {
  description = "Flow log ID."
  value       = module.this.id
}

output "target_resource_id" {
  description = "Network under observation."
  value       = module.this.target_resource_id
}

output "retention_days" {
  description = "Requested storage retention in days."
  value       = module.this.retention_days
}
