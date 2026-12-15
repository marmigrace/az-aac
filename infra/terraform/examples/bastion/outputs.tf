output "id" {
  description = "Host ID."
  value       = module.this.id
}

output "sku" {
  description = "Host tier."
  value       = module.this.sku
}

output "subnet_id" {
  description = "Subnet used by the host."
  value       = module.this.subnet_id
}
