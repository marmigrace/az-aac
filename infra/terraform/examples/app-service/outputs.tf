output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "name" {
  description = "Resolved service name."
  value       = module.service.name
}

output "plan_id" {
  description = "Resource ID for worker monitoring."
  value       = module.service.plan_id
}

output "worker_count" {
  description = "Initial Premium worker count."
  value       = module.service.worker_count
}
