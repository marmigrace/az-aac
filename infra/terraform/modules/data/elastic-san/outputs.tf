output "private_endpoint_id" {
  description = "Endpoint for the approved network path."
  value       = azurerm_private_endpoint.service.id
}

output "group_name" {
  description = "Endpoint group identifier within the SAN."
  value       = azurerm_elastic_san_volume_group.this.name
}

output "encryption_type" {
  description = "Encryption at rest selected for this volume group."
  value       = azurerm_elastic_san_volume_group.this.encryption_type
}

output "transport_exception_ref" {
  description = "Reference to the external transport decision."
  value       = var.transport_exception_ref
}

output "private_san_review_ref" {
  description = "Reference to evidence of blocked public SAN access."
  value       = var.private_san_review_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = azurerm_elastic_san_volume_group.this.id
}
