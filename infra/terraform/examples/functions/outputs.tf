output "id" {
  description = "Azure resource ID for the platform owner."
  value       = module.service.id
}

output "name" {
  description = "Resolved service name."
  value       = module.service.name
}

output "plan_id" {
  description = "Flex Consumption plan ID."
  value       = module.service.plan_id
}

output "maximum_instance_count" {
  description = "Configured scale limit."
  value       = module.service.maximum_instance_count
}
