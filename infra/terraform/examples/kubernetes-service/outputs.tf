output "id" {
  value = module.kubernetes_service.id
}

output "private_fqdn" {
  value = module.kubernetes_service.private_fqdn
}

output "diagnostic_setting_name" {
  description = "Name of the diagnostic setting, or null when no workspace was given."
  value       = one(module.diagnostic_setting[*].name)
}
