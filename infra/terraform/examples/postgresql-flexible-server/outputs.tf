output "id" {
  value = module.postgresql.id
}

output "name" {
  value = module.postgresql.name
}

output "fqdn" {
  value = module.postgresql.fqdn
}

output "diagnostic_setting_name" {
  description = "Name of the diagnostic setting, or null when no workspace was given."
  value       = one(module.diagnostic_setting[*].name)
}
