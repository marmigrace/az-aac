output "id" {
  description = "Resource ID to hand to the connection owner."
  value       = module.this.id
}

output "public_ip_ids" {
  description = "Public IP resource IDs by gateway instance."
  value       = module.this.public_ip_ids
}
