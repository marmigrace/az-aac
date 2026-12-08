terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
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

provider "azapi" {
  subscription_id = var.subscription_id
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

module "event_hubs" {
  source                     = "../../modules/integration/event-hubs"
  name                       = var.name
  resource_group_name        = var.resource_group_name
  location                   = var.location
  tags                       = var.tags
  sku                        = var.sku
  capacity                   = var.capacity
  event_hubs                 = var.event_hubs
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  private_dns_zone_id        = var.private_dns_zone_id

  maximum_throughput_units       = var.maximum_throughput_units
  trusted_service_access_enabled = var.trusted_service_access_enabled
  lock                           = var.lock
  enable_telemetry               = var.enable_telemetry
}
