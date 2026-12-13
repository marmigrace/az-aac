output "id" {
  description = "Regional load balancer ID."
  value       = module.this.id
}

output "backend_pool_id" {
  description = "Pool ID for separately managed interfaces."
  value       = module.this.backend_pool_id
}

output "frontend_address" {
  description = "Assigned private address for the DNS owner."
  value       = module.this.frontend_address
}
