terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
    azurerm = {
      source = "hashicorp/azurerm"
      # 4.11 added target_resource_id on the flow log.
      version = ">= 4.11, < 5.0"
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
  name                = "nsg-${trimprefix(var.name, "vnet-")}"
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

# Virtual network flow log in an existing Network Watcher. Off unless supplied.
resource "azurerm_network_watcher_flow_log" "this" {
  count                = var.flow_log == null ? 0 : 1
  name                 = "${var.name}-flowlog"
  network_watcher_name = var.flow_log.network_watcher_name
  resource_group_name  = var.flow_log.network_watcher_resource_group_name
  target_resource_id   = module.virtual_network.id
  storage_account_id   = var.flow_log.storage_account_id
  enabled              = true
  tags                 = var.tags

  retention_policy {
    enabled = true
    days    = var.flow_log.retention_days
  }

  dynamic "traffic_analytics" {
    for_each = var.flow_log.workspace == null ? [] : [var.flow_log.workspace]
    content {
      enabled               = true
      workspace_id          = traffic_analytics.value.workspace_id
      workspace_region      = traffic_analytics.value.region
      workspace_resource_id = traffic_analytics.value.resource_id
    }
  }
}
