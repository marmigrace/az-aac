output "policy_id" {
  description = "Dedicated Enhanced VM backup policy ID."
  value       = module.backup.policy_id
}

output "protected_item_id" {
  description = "Protected item identifier, not evidence of a usable backup."
  value       = module.backup.protected_item_id
}

output "schedule" {
  description = "Requested VM, vault and daily schedule."
  value       = module.backup.schedule
}
