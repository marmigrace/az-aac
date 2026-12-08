terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.0, < 5.0"
    }
  }
}

provider "azapi" {
  subscription_id = var.subscription_id
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

locals {
  parent_id = "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group_name}"
  # Azure reserved subnets cannot take a network security group.
  no_nsg = ["GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet"]
}

# One NSG with only Azure's default rules. Add rules from your approved flows.
resource "azurerm_network_security_group" "this" {
  name                = "${var.name}-nsg"
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}

module "virtual_network" {
  source        = "../../modules/networking/virtual-network"
  name          = var.name
  parent_id     = local.parent_id
  location      = var.location
  address_space = var.address_space
  tags          = var.tags
  subnets = {
    for key, subnet in var.subnets : key => {
      name                      = subnet.name
      address_prefixes          = subnet.address_prefixes
      network_security_group_id = contains(local.no_nsg, subnet.name) ? null : azurerm_network_security_group.this.id
    }
  }
}
