locals {
  registry_dns_enabled = length(var.private_registry_connections) > 0 && var.private_registry_dns != null
  registry_client_keys = toset(flatten([for connection in var.private_registry_connections : concat(connection.network_key == "hub" ? [] : [connection.network_key], tolist(connection.client_spoke_keys))]))
  registry_dns_links = local.registry_dns_enabled ? merge(
    { for key in local.registry_client_keys : "spoke-${key}" => module.spoke[key].id },
    (try(var.private_registry_dns.link_hub, false) || anytrue([for connection in var.private_registry_connections : connection.network_key == "hub"])) ? { hub = module.hub.id } : {}
  ) : {}
  registry_zone_id = local.registry_dns_enabled ? (
    var.private_registry_dns.existing_zone_id == null ? module.registry_dns[0].id : var.private_registry_dns.existing_zone_id
  ) : null
}

module "registry_dns" {
  count = local.registry_dns_enabled ? (var.private_registry_dns.existing_zone_id == null ? 1 : 0) : 0

  source                = "../../modules/networking/private-dns-zone"
  name                  = "privatelink.azurecr.io"
  resource_group_name   = var.private_registry_dns.resource_group_name
  virtual_network_links = local.registry_dns_links
  tags                  = var.tags
}

resource "azurerm_private_dns_zone_virtual_network_link" "existing_registry" {
  for_each = local.registry_dns_enabled ? (var.private_registry_dns.existing_zone_id != null ? local.registry_dns_links : {}) : {}

  name                  = each.key
  resource_group_name   = var.private_registry_dns.resource_group_name
  private_dns_zone_name = "privatelink.azurecr.io"
  virtual_network_id    = each.value
  registration_enabled  = false
  resolution_policy     = "Default"
  tags                  = var.tags
}

module "private_registry_endpoint" {
  for_each = var.private_registry_connections

  source              = "../../modules/networking/private-endpoint"
  name                = each.value.name
  resource_group_name = each.value.resource_group_name
  location            = var.location
  subnet_id           = each.value.network_key == "hub" ? module.hub.subnet_ids[each.value.subnet_key] : module.spoke[each.value.network_key].subnet_ids[each.value.subnet_key]
  target              = { service = "container-registry", resource_id = each.value.registry_id }
  private_dns_zone_id = local.registry_zone_id
  ownership_confirmed = each.value.ownership_confirmed
  tags                = var.tags
}
