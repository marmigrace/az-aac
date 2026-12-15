output "licence_type" {
  description = "Requested SQL Server billing model."
  value       = one(azurerm_mssql_virtual_machine.this[*].sql_license_type)
}

output "connectivity" {
  description = "Requested SQL connectivity profile."
  value       = one(azurerm_mssql_virtual_machine.this[*].sql_connectivity_type)
}

output "licence_review_ref" {
  description = "Caller reference for the independent licence check."
  value       = var.licence_review_ref
}

output "id" {
  description = "Azure resource ID of the managed object."
  value       = var.host == null ? azurerm_mssql_virtual_machine.this[0].id : azurerm_linux_virtual_machine.host[0].id
}

output "host_profile" {
  description = "Planned Linux host configuration. Null for an existing Windows registration."
  value = var.host == null ? null : {
    image_version_id = azurerm_linux_virtual_machine.host[0].source_image_id
    zone             = azurerm_linux_virtual_machine.host[0].zone
    size             = azurerm_linux_virtual_machine.host[0].size
    listener_port    = one([for rule in azurerm_network_security_group.host[0].security_rule : rule.destination_port_range if rule.name == "database"])
    disk_ids         = { for key, disk in azurerm_managed_disk.host : key => disk.id }
  }
}
