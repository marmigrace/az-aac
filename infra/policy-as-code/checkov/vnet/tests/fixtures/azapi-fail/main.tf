resource "azapi_resource" "no_nsg" {
  type      = "Microsoft.Network/virtualNetworks/subnets@2024-07-01"
  name      = "no-nsg"
  parent_id = azapi_resource.vnet.id
  body = {
    properties = {
      addressPrefixes       = ["192.0.2.0/27"]
      defaultOutboundAccess = false
    }
  }
}

resource "azapi_resource" "open" {
  type      = "Microsoft.Network/virtualNetworks/subnets@2024-07-01"
  name      = "open"
  parent_id = azapi_resource.vnet.id
  body = {
    properties = {
      addressPrefixes       = ["192.0.2.32/27"]
      defaultOutboundAccess = true
      networkSecurityGroup = {
        id = azurerm_network_security_group.app.id
      }
    }
  }
}
