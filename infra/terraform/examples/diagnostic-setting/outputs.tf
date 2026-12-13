output "diagnostic_setting_id" {
  description = "Azure Monitor diagnostic setting ID."
  value       = module.this.diagnostic_setting_id
}

output "name" {
  description = "Configured setting name."
  value       = module.this.name
}
