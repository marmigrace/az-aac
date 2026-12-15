output "private_endpoint_id" {
  description = "Endpoint for the approved network path."
  value       = module.service.private_endpoint_id
}

output "group_name" {
  description = "Endpoint group identifier within the SAN."
  value       = module.service.group_name
}

output "encryption_type" {
  description = "Encryption at rest selected for this volume group."
  value       = module.service.encryption_type
}

output "transport_exception_ref" {
  description = "Reference to the external transport decision."
  value       = module.service.transport_exception_ref
}

output "private_san_review_ref" {
  description = "Reference to evidence of blocked public SAN access."
  value       = module.service.private_san_review_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = module.service.id
}

output "san_id" {
  description = "Parent SAN ID for the managed volume group."
  value       = module.service.san_id
}

output "provisioned_volumes_gib" {
  description = "Configured volume sizes by stable name."
  value       = module.service.provisioned_volumes_gib
}

output "iscsi_targets" {
  description = "Keep target details private. Operators must verify DNS and authorised connectivity before use."
  value       = module.service.iscsi_targets
  sensitive   = true
}
