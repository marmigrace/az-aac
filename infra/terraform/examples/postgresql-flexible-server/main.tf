terraform {
  required_version = ">= 1.11, < 2.0"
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

# The server log setting (PG-STD-006). It is created only when a workspace is given,
# and it sends PostgreSQLLogs to a resource-specific table (PGSQLServerLogs).
module "diagnostic_setting" {
  count  = var.log_analytics_workspace_id == null ? 0 : 1
  source = "../../modules/management/diagnostic-setting"

  enabled                        = true
  name                           = "diag-${var.name}"
  resource_id                    = module.postgresql.id
  workspace_id                   = var.log_analytics_workspace_id
  log_categories                 = ["PostgreSQLLogs"]
  log_analytics_destination_type = "Dedicated"
}
