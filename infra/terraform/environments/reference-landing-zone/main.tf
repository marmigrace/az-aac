terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
  # No backend block. See README.md, "State management".
}

provider "azapi" {
  subscription_id = var.subscription_id
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

module "hub" {
  source        = "../../modules/networking/virtual-network"
  name          = var.hub.name
  parent_id     = "/subscriptions/${var.subscription_id}/resourceGroups/${var.hub.resource_group_name}"
  location      = var.location
  address_space = var.hub.address_space
  tags          = var.tags
  subnets       = var.hub.subnets
}

module "spoke" {
  source   = "../../modules/networking/virtual-network"
  for_each = local.inspected_spokes

  name          = each.value.name
  parent_id     = "/subscriptions/${var.subscription_id}/resourceGroups/${each.value.resource_group_name}"
  location      = var.location
  address_space = each.value.address_space
  tags          = var.tags
  subnets       = each.value.subnets
}

# HUB-STD-002: one peering in each direction for every spoke, with virtual
# network access allowed. HUB-STD-007 and HUB-STD-008: forwarded traffic and
# gateway transit are off unless an input turns them on.
resource "azurerm_virtual_network_peering" "hub_to_spoke" {
  for_each = var.spokes

  name                         = "peer-${var.hub.name}-to-${each.value.name}"
  resource_group_name          = var.hub.resource_group_name
  virtual_network_name         = module.hub.name
  remote_virtual_network_id    = module.spoke[each.key].id
  allow_virtual_network_access = true
  allow_forwarded_traffic      = contains(local.inspection_spoke_keys, each.key) || var.peering_allow_forwarded_traffic
  allow_gateway_transit        = var.peering_allow_gateway_transit
  use_remote_gateways          = false
}

resource "azurerm_virtual_network_peering" "spoke_to_hub" {
  for_each = var.spokes

  name                         = "peer-${each.value.name}-to-${var.hub.name}"
  resource_group_name          = each.value.resource_group_name
  virtual_network_name         = module.spoke[each.key].name
  remote_virtual_network_id    = module.hub.id
  allow_virtual_network_access = true
  allow_forwarded_traffic      = contains(local.inspection_spoke_keys, each.key) || var.peering_allow_forwarded_traffic
  allow_gateway_transit        = false
  use_remote_gateways          = var.peering_use_remote_gateways
}
