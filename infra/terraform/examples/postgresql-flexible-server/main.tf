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

module "postgresql" {
  source                     = "../../modules/data/postgresql-flexible-server"
  name                       = var.name
  resource_group_name        = var.resource_group_name
  location                   = var.location
  tags                       = var.tags
  sku_name                   = var.sku_name
  server_version             = var.server_version
  storage_mb                 = var.storage_mb
  entra_administrator        = var.entra_administrator
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  private_dns_zone_id        = var.private_dns_zone_id

  storage_autogrow_enabled     = var.storage_autogrow_enabled
  ssl_min_protocol_version     = var.ssl_min_protocol_version
  high_availability_mode       = var.high_availability_mode
  backup_retention_days        = var.backup_retention_days
  geo_redundant_backup_enabled = var.geo_redundant_backup_enabled
  maintenance_window           = var.maintenance_window
  diagnostic_settings          = var.diagnostic_settings
  lock                         = var.lock
  enable_telemetry             = var.enable_telemetry
}
