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

output "san_id" {
  description = "Parent SAN ID for the managed volume group."
  value       = local.san_id
}

output "provisioned_volumes_gib" {
  description = "Configured volume sizes by stable name."
  value       = { for name, volume in azurerm_elastic_san_volume.this : name => volume.size_in_gib }
}

output "iscsi_targets" {
  description = "Keep target details private. Operators must verify DNS and authorised connectivity before use."
  value = { for name, volume in azurerm_elastic_san_volume.this : name => {
    volume_id = volume.id
    iqn       = volume.target_iqn
    hostname  = volume.target_portal_hostname
    port      = volume.target_portal_port
  } }
  sensitive = true
}
