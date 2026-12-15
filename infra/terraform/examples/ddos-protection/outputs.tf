output "id" {
  description = "Plan ID to supply to the virtual network owner."
  value       = module.this.id
}

output "alert_ids" {
  description = "Alert IDs keyed by public address label."
  value       = module.this.alert_ids
}
