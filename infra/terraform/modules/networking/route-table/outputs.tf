output "route_table_ids" {
  description = "Source and destination table IDs for the owning subnets' route_table_id inputs."
  value       = { for side, table in azurerm_route_table.this : side => table.id }
}
output "routes" {
  description = "Planned route for each side. Effective routes still require verification."
  value       = { for side, table in azurerm_route_table.this : side => one(table.route) }
}
