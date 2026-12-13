output "id" {
  description = "Gateway ID after the public address association."
  value       = module.this.id
}

output "public_ip_id" {
  description = "Associated address ID."
  value       = module.this.public_ip_id
}

output "outbound_address" {
  description = "Allocated outbound address for authorised recipients."
  value       = module.this.outbound_address
}
