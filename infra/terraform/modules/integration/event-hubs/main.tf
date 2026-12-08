terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    # Used by the Azure Verified Module.
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.12, < 5.0"
    }
  }
}

locals {
  # EH-STD-001: public network access is off. With no IP or virtual network rule,
  # Azure keeps the default action at Allow even when Deny is sent, so sending
  # Deny changes every later plan. A change that opens a public path must send
  # Deny with at least one rule.
  network_rulesets = {
    default_action                 = "Allow"
    public_network_access_enabled  = false
    trusted_service_access_enabled = var.trusted_service_access_enabled
  }

  private_endpoints = {
    namespace = {
      name                          = "pep-${var.name}"
      subnet_resource_id            = var.private_endpoint_subnet_id
      private_dns_zone_resource_ids = [var.private_dns_zone_id]
      tags                          = var.tags
    }
  }

  event_hubs = {
    for name, hub in var.event_hubs : name => {
      namespace_name      = var.name
      resource_group_name = var.resource_group_name
      partition_count     = hub.partition_count
      message_retention   = hub.message_retention_days
    }
  }

  consumer_groups = merge([
    for hub_name, hub in var.event_hubs : {
      for group in hub.consumer_groups : "${hub_name}/${group}" => {
        eventhub_name = hub_name
        name          = group
      }
    }
  ]...)
}

# The Microsoft module sets minimum TLS 1.2 itself and offers no input for it.
module "namespace" {
  source  = "Azure/avm-res-eventhub-namespace/azurerm"
  version = "0.2.0"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags

  sku                      = var.sku
  capacity                 = var.capacity
  auto_inflate_enabled     = var.maximum_throughput_units != null
  maximum_throughput_units = var.maximum_throughput_units

  public_network_access_enabled = false
  local_authentication_enabled  = false
  network_rulesets              = local.network_rulesets
  private_endpoints             = local.private_endpoints

  event_hubs = local.event_hubs

  lock             = var.lock
  enable_telemetry = var.enable_telemetry
}

# The Microsoft module creates no consumer groups.
resource "azurerm_eventhub_consumer_group" "this" {
  for_each = local.consumer_groups

  name                = each.value.name
  eventhub_name       = each.value.eventhub_name
  namespace_name      = var.name
  resource_group_name = var.resource_group_name

  depends_on = [module.namespace]
}
