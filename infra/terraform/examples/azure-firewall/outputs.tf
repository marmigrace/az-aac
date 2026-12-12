output "id" {
  description = "Azure resource ID."
  value       = module.azure_firewall.id
}

output "name" {
  description = "Resource name."
  value       = module.azure_firewall.name
}

output "private_ip_address" {
  description = "Firewall private address. Verify it before changing routes."
  value       = module.azure_firewall.private_ip_address
  sensitive   = true
}

output "firewall_policy_id" {
  description = "Policy ID associated with the firewall."
  value       = module.azure_firewall.firewall_policy_id
}
