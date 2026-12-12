output "id" {
  description = "Azure resource ID."
  value       = module.firewall_policy.id
}

output "name" {
  description = "Resource name."
  value       = module.firewall_policy.name
}

output "sku" {
  description = "Policy tier."
  value       = module.firewall_policy.sku
}

output "threat_intelligence_mode" {
  description = "Configured threat intelligence mode."
  value       = module.firewall_policy.threat_intelligence_mode
}
