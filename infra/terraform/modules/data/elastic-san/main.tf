data "azurerm_client_config" "current" {
  lifecycle {
    postcondition {
      condition = (
        startswith(lower(var.private_endpoint_subnet_id), "/subscriptions/${lower(self.subscription_id)}/") &&
        (var.elastic_san_id == null ? true : startswith(lower(var.elastic_san_id), "/subscriptions/${lower(self.subscription_id)}/"))
      )
      error_message = "Use the deployment subscription for both the endpoint subnet and the SAN."
    }
  }
}

locals {
  san_id = var.managed_san == null ? var.elastic_san_id : azapi_resource.san[0].id
}

# ESAN-STD-003, 008, 016, 017. AzureRM 4.81 does not expose the public access switch.
resource "azapi_resource" "san" {
  count     = var.managed_san == null ? 0 : 1
  type      = "Microsoft.ElasticSan/elasticSans@2025-09-01"
  parent_id = "/subscriptions/${data.azurerm_client_config.current.subscription_id}/resourceGroups/${var.resource_group_name}"
  name      = var.managed_san.name
  location  = var.location
  tags      = var.tags
  body = {
    properties = {
      publicNetworkAccess     = "Disabled"
      sku                     = { name = "Premium_ZRS", tier = "Premium" }
      baseSizeTiB             = var.managed_san.base_size_tib
      extendedCapacitySizeTiB = var.managed_san.extended_size_tib
    }
  }
  lifecycle {
    prevent_destroy = true
  }
}

resource "azurerm_elastic_san_volume_group" "this" {
  depends_on      = [data.azurerm_client_config.current]
  name            = var.name
  elastic_san_id  = local.san_id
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
    private_connection_resource_id = local.san_id
    subresource_names              = [azurerm_elastic_san_volume_group.this.name]
  }
  private_dns_zone_group {
    name                 = "service"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}

resource "azurerm_elastic_san_volume" "this" {
  for_each        = var.managed_san == null ? {} : var.managed_san.volumes_gib
  name            = each.key
  volume_group_id = azurerm_elastic_san_volume_group.this.id
  size_in_gib     = each.value

  depends_on = [azurerm_private_endpoint.service]

  lifecycle {
    prevent_destroy = true
  }
}
