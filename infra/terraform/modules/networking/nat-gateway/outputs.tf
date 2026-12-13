output "id" {
  description = "Gateway ID after the public address association."
  value       = azurerm_nat_gateway_public_ip_association.egress.nat_gateway_id
}

output "public_ip_id" {
  description = "Associated address ID."
  value       = azurerm_nat_gateway_public_ip_association.egress.public_ip_address_id
}

output "outbound_address" {
  description = "Allocated outbound address for authorised recipients."
  value       = azurerm_public_ip.egress.ip_address
}
