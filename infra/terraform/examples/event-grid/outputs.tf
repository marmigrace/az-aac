output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "name" {
  description = "Resolved service name."
  value       = module.service.name
}

output "topic_id" {
  description = "Namespace topic resource ID for subscriber onboarding."
  value       = module.service.topic_id
}

output "topic_name" {
  description = "Namespace topic name."
  value       = module.service.topic_name
}
