terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
}

# Keep the complete custom rule set in one resource. The subnet owner
# separately associates this group through network_security_group_id.
resource "azurerm_network_security_group" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags

  dynamic "security_rule" {
    for_each = var.rules
    content {
      name                       = security_rule.value.name
      description                = security_rule.value.flow_id
      priority                   = security_rule.value.priority
      direction                  = security_rule.value.direction
      access                     = "Allow"
      protocol                   = security_rule.value.protocol
      source_port_range          = "*"
      destination_port_range     = tostring(security_rule.value.destination_port)
      source_address_prefix      = security_rule.value.direction == "Inbound" ? security_rule.value.peer_cidr : security_rule.value.local_cidr
      destination_address_prefix = security_rule.value.direction == "Inbound" ? security_rule.value.local_cidr : security_rule.value.peer_cidr
    }
  }

  # HUB-STD-004. These follow approved allows and precede the Azure defaults.
  security_rule {
    name                       = "deny-peer-inbound"
    priority                   = 4095
    direction                  = "Inbound"
    access                     = "Deny"
    protocol                   = "*"
    source_port_range          = "*"
    destination_port_range     = "*"
    source_address_prefixes    = var.peer_cidrs
    destination_address_prefix = var.subnet_cidr
  }
  security_rule {
    name                         = "deny-peer-outbound"
    priority                     = 4096
    direction                    = "Outbound"
    access                       = "Deny"
    protocol                     = "*"
    source_port_range            = "*"
    destination_port_range       = "*"
    source_address_prefix        = var.subnet_cidr
    destination_address_prefixes = var.peer_cidrs
  }
}
