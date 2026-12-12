output "fqdn" {
  description = "Generated DNS name for review by the domain owner."
  value       = module.this.fqdn
}

output "id" {
  description = "Traffic Manager profile resource ID."
  value       = module.this.id
}

output "priorities" {
  description = "Endpoint priorities by role."
  value       = module.this.priorities
}
