output "id" {
  value = module.vault.resource_id
}

output "name" {
  value      = var.name
  depends_on = [module.vault]
}

output "uri" {
  value = module.vault.uri
}
