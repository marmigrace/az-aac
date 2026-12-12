resource "azurerm_virtual_network_gateway" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  type                = "Vpn"
  vpn_type            = "RouteBased"
  sku                 = "VpnGw2AZ"
  generation          = "Generation2"
  active_active       = true
  bgp_enabled         = false

  dynamic "ip_configuration" {
    for_each = var.public_ip_ids
    content {
      name                          = "gateway-${ip_configuration.key + 1}"
      private_ip_address_allocation = "Dynamic"
      public_ip_address_id          = ip_configuration.value
      subnet_id                     = var.gateway_subnet_id
    }
  }

  tags = var.tags
}
