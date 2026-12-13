resource "azurerm_kusto_cluster" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  sku {
    name     = "Standard_E8ads_v5"
    capacity = 3
  }
  zones                              = ["1", "2", "3"]
  public_network_access_enabled      = false
  outbound_network_access_restricted = true
  allowed_fqdns                      = []
  trusted_external_tenants           = []
  disk_encryption_enabled            = true
  purge_enabled                      = false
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
    private_connection_resource_id = azurerm_kusto_cluster.this.id
    subresource_names              = ["cluster"]
  }
  private_dns_zone_group {
    name                 = "service"
    private_dns_zone_ids = [var.cluster_zone_id, var.blob_zone_id, var.queue_zone_id, var.table_zone_id]
  }
}

resource "azurerm_management_lock" "protect" {
  name       = "lock-${var.name}"
  scope      = azurerm_kusto_cluster.this.id
  lock_level = "ReadOnly"
  depends_on = [azurerm_private_endpoint.service]
}
