data "azurerm_subnet" "bastion" {
  name                 = "AzureBastionSubnet"
  virtual_network_name = var.virtual_network_name
  resource_group_name  = var.network_resource_group_name
}

resource "azurerm_bastion_host" "this" {
  name                      = var.name
  location                  = var.location
  resource_group_name       = var.resource_group_name
  sku                       = "Premium"
  scale_units               = var.scale_units
  tunneling_enabled         = true
  ip_connect_enabled        = false
  copy_paste_enabled        = false
  file_copy_enabled         = false
  shareable_link_enabled    = false
  kerberos_enabled          = false
  session_recording_enabled = false
  tags                      = var.tags

  ip_configuration {
    name      = "private"
    subnet_id = data.azurerm_subnet.bastion.id
  }

  lifecycle {
    precondition {
      condition     = try(cidrnetmask(one(data.azurerm_subnet.bastion.address_prefixes)) != "" && tonumber(split("/", one(data.azurerm_subnet.bastion.address_prefixes))[1]) <= 26, false)
      error_message = "Use a dedicated AzureBastionSubnet with a single IPv4 range of /26 or larger."
    }
  }
}
