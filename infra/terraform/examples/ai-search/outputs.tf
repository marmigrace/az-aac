output "search_units" {
  description = "Dedicated units to price before deployment."
  value       = module.this.search_units
}

output "service_id" {
  description = "Private endpoint target and service scope."
  value       = module.this.service_id
}

output "service_name" {
  description = "Service name for private DNS checks."
  value       = module.this.service_name
}
