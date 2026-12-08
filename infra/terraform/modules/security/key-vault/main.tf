terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    # Used by the Azure Verified Module.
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

locals {
  network_acls = {
    default_action = "Deny"
    bypass         = var.trusted_service_access_enabled ? "AzureServices" : "None"
  }

  private_endpoints = {
    vault = {
      name                          = "pep-${var.name}"
      subnet_resource_id            = var.private_endpoint_subnet_id
      private_dns_zone_resource_ids = [var.private_dns_zone_id]
      tags                          = var.tags
    }
  }
}

# No secrets, keys, certificates or role assignments are passed.
module "vault" {
  source  = "Azure/avm-res-keyvault-vault/azurerm"
  version = "0.13.2"

  name      = var.name
  parent_id = var.parent_id
  location  = var.location
  tenant_id = var.tenant_id
  tags      = var.tags

  sku_name                   = var.sku_name
  soft_delete_retention_days = var.soft_delete_retention_days
  purge_protection_enabled   = var.purge_protection

  # Azure RBAC authorises data access.
  legacy_access_policies_enabled          = false
  public_network_access_enabled           = false
  network_acls                            = local.network_acls
  private_endpoints                       = local.private_endpoints
  private_endpoints_manage_dns_zone_group = true

  enabled_for_deployment          = false
  enabled_for_disk_encryption     = false
  enabled_for_template_deployment = false

  diagnostic_settings = var.diagnostic_settings
  lock                = var.lock
  enable_telemetry    = var.enable_telemetry
}
