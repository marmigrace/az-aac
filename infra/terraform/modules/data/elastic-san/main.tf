resource "azurerm_elastic_san_volume_group" "this" {
  name            = var.name
  elastic_san_id  = var.elastic_san_id
  protocol_type   = "Iscsi"
  encryption_type = "EncryptionAtRestWithPlatformKey"
}

resource "azurerm_private_endpoint" "service" {
  name                = "pep-${var.name}"
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.private_endpoint_subnet_id
  private_service_connection {
    name                           = "psc-${var.name}"
    is_manual_connection           = false
    private_connection_resource_id = var.elastic_san_id
    subresource_names              = [azurerm_elastic_san_volume_group.this.name]
  }
  private_dns_zone_group {
    name                 = "service"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}
