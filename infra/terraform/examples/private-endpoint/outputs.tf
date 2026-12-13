output "id" {
  value = module.private_endpoint.id
}

output "private_dns_zone_group_id" {
  value = module.private_endpoint.private_dns_zone_group_id
}

output "connection" {
  value = module.private_endpoint.connection
}
