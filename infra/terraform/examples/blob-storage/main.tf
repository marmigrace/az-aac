terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
  # Shared Key is off (BLOB-STD-002), so the provider uses Microsoft Entra ID
  # for data plane calls.
  storage_use_azuread = true
}

module "blob_storage" {
  source                     = "../../modules/data/blob-storage"
  name                       = var.name
  resource_group_name        = var.resource_group_name
  location                   = var.location
  tags                       = var.tags
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  private_dns_zone_id        = var.private_dns_zone_id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  account_replication_type       = var.account_replication_type
  soft_delete_retention_days     = var.soft_delete_retention_days
  version_retention_days         = var.version_retention_days
  trusted_service_access_enabled = var.trusted_service_access_enabled
  defender_for_storage_enabled   = var.defender_for_storage_enabled
  lock                           = var.lock
}
