# The network owner provides the subnet, zone, VNet links and resolver path.
resource "azurerm_private_endpoint" "this" {
  name                = "pep-${var.environment_name}"
  location            = var.location
  resource_group_name = var.resource_group_name
  subnet_id           = var.private_endpoint_subnet_id

  private_service_connection {
    name                           = "psc-${var.environment_name}"
    private_connection_resource_id = azurerm_container_app_environment.this.id
    subresource_names              = ["managedEnvironments"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }

  tags = var.tags
}
