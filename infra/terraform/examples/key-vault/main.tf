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
}

module "key_vault" {
  source                     = "../../modules/security/key-vault"
  name                       = var.name
  parent_id                  = local.parent_id
  location                   = var.location
  tenant_id                  = var.tenant_id
  tags                       = var.tags
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  private_dns_zone_id        = var.private_dns_zone_id

  sku_name                       = var.sku_name
  soft_delete_retention_days     = var.soft_delete_retention_days
  purge_protection               = var.purge_protection
  trusted_service_access_enabled = var.trusted_service_access_enabled
  diagnostic_settings            = var.diagnostic_settings
  lock                           = var.lock
  enable_telemetry               = var.enable_telemetry
}
