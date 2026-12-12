output "route_table_ids" {
  value = module.route_table.route_table_ids
}

output "routes" {
  sensitive = true
  value     = module.route_table.routes
}
