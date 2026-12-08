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
  authentication = {
    active_directory_auth_enabled = true
    password_auth_enabled         = false
    tenant_id                     = var.entra_administrator.tenant_id
  }

  ad_administrator = {
    primary = {
      tenant_id      = var.entra_administrator.tenant_id
      object_id      = var.entra_administrator.object_id
      principal_name = var.entra_administrator.principal_name
      principal_type = var.entra_administrator.principal_type
    }
  }

  server_configuration = {
    require_secure_transport = {
      name   = "require_secure_transport"
      config = "on"
    }
    ssl_min_protocol_version = {
      name   = "ssl_min_protocol_version"
      config = var.ssl_min_protocol_version
    }
  }

  high_availability = var.high_availability_mode == null ? null : {
    mode = var.high_availability_mode
  }

  private_endpoints = {
    server = {
      name                          = "pep-${var.name}"
      subnet_resource_id            = var.private_endpoint_subnet_id
      private_dns_zone_resource_ids = [var.private_dns_zone_id]
      tags                          = var.tags
    }
  }
}

module "server" {
  source  = "Azure/avm-res-dbforpostgresql-flexibleserver/azurerm"
  version = "0.3.0"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags

  sku_name          = var.sku_name
  server_version    = var.server_version
  storage_mb        = var.storage_mb
  auto_grow_enabled = var.storage_autogrow_enabled

  # The Microsoft module's default firewall rule allows every IPv4 address.
  public_network_access_enabled = false
  firewall_rules                = {}
  private_endpoints             = local.private_endpoints

  authentication       = local.authentication
  ad_administrator     = local.ad_administrator
  server_configuration = local.server_configuration

  high_availability            = local.high_availability
  backup_retention_days        = var.backup_retention_days
  geo_redundant_backup_enabled = var.geo_redundant_backup_enabled
  maintenance_window           = var.maintenance_window

  diagnostic_settings = var.diagnostic_settings
  lock                = var.lock
  enable_telemetry    = var.enable_telemetry
}
