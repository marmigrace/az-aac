# Added by the test kit to its copy of the Container Registry example, so the
# registry has a private endpoint and a DNS zone group (ACR-STD-002). The kit
# makes the network and the privatelink.azurecr.io zone first.
variable "private_endpoint_subnet_id" {
  description = "Subnet for the registry's private endpoint."
  type        = string
}

variable "private_dns_zone_id" {
  description = "ID of the privatelink.azurecr.io private DNS zone."
  type        = string
}

resource "azurerm_private_endpoint" "registry" {
  depends_on = [module.registry]

  name                          = "pep-${var.name}"
  resource_group_name           = var.resource_group_name
  location                      = var.location
  subnet_id                     = var.private_endpoint_subnet_id
  tags                          = var.tags
  custom_network_interface_name = "nic-${var.name}"

  private_service_connection {
    name                           = "psc-${var.name}"
    private_connection_resource_id = "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group_name}/providers/Microsoft.ContainerRegistry/registries/${var.name}"
    subresource_names              = ["registry"]
    is_manual_connection           = true
    request_message                = "Review the disposable registry private endpoint."
  }

  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}

output "private_endpoint_id" {
  value = azurerm_private_endpoint.registry.id
}
