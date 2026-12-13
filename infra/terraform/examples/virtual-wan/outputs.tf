output "id" {
  description = "WAN ID."
  value       = module.this.id
}

output "hub_id" {
  description = "Regional hub ID for later connection review."
  value       = module.this.hub_id
}

output "hub_prefix" {
  description = "Reserved hub address space."
  value       = module.this.hub_prefix
}
