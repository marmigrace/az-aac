terraform {
  required_version = ">= 1.16, < 2.0"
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

module "log_analytics_workspace" {
  source            = "../../modules/management/log-analytics-workspace"
  name              = var.name
  parent_id         = local.parent_id
  location          = var.location
  retention_in_days = var.retention_in_days
  tags              = var.tags

  public_network_access_for_query_enabled     = var.public_network_access_for_query_enabled
  public_network_access_for_ingestion_enabled = var.public_network_access_for_ingestion_enabled
  local_authentication_enabled                = var.local_authentication_enabled
  resource_only_permissions_allowed           = var.resource_only_permissions_allowed
  daily_quota_gb                              = var.daily_quota_gb
  tables                                      = var.tables
  diagnostic_settings                         = var.diagnostic_settings
  lock                                        = var.lock
  application_insights                        = var.application_insights
}
