output "id" {
  description = "Regional load balancer ID."
  value       = azurerm_lb.this.id
}

output "backend_pool_id" {
  description = "Pool ID for separately managed interfaces."
  value       = azurerm_lb_backend_address_pool.servers.id
}

output "frontend_address" {
  description = "Assigned private address for the DNS owner."
  value       = azurerm_lb.this.private_ip_address
}
