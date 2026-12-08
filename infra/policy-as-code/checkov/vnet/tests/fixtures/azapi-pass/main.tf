resource "azapi_resource" "app" {
  type      = "Microsoft.Network/virtualNetworks/subnets@2024-07-01"
  name      = "app"
  parent_id = azapi_resource.vnet.id
  body = {
    properties = {
      addressPrefixes       = ["192.0.2.0/27"]
      defaultOutboundAccess = false
      networkSecurityGroup = {
        id = azurerm_network_security_group.app.id
      }
    }
  }
}

resource "azapi_resource" "gateway" {
  type      = "Microsoft.Network/virtualNetworks/subnets@2024-07-01"
  name      = "GatewaySubnet"
  parent_id = azapi_resource.vnet.id
  body = {
    properties = {
      addressPrefixes       = ["192.0.2.32/27"]
      defaultOutboundAccess = false
    }
  }
}
