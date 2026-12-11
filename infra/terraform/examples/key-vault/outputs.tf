output "id" {
  value = module.key_vault.id
}

output "name" {
  value = module.key_vault.name
}

output "uri" {
  value = module.key_vault.uri
}

output "diagnostic_setting_name" {
  description = "Name of the audit log diagnostic setting, or null when no workspace was given."
  value       = one(module.diagnostic_setting[*].name)
}
