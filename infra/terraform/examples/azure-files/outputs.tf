output "private_endpoint_id" {
  description = "File private endpoint ID."
  value       = module.service.private_endpoint_id
}

output "protocol" {
  description = "Planned share protocol."
  value       = module.service.protocol
}

output "quota_gib" {
  description = "Planned share quota in GiB."
  value       = module.service.quota_gib
}

output "share_id" {
  description = "File share resource ID."
  value       = module.service.share_id
}

output "storage_account_id" {
  description = "Dedicated file account ID."
  value       = module.service.storage_account_id
}

output "unc_path" {
  description = "Client mount path with the normal file service hostname."
  value       = module.service.unc_path
}
