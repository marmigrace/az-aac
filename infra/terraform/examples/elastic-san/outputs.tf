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
