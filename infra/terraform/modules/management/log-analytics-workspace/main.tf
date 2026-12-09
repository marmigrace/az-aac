terraform {
  required_version = ">= 1.16, < 2.0"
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
  resource_group_name = regex("/resourceGroups/([^/]+)$", var.parent_id)[0]
}

# Optional. Workspace-based, so its data lands in the workspace below.
resource "azurerm_application_insights" "this" {
  count = var.application_insights == null ? 0 : 1

  name                         = var.application_insights.name
  resource_group_name          = local.resource_group_name
  location                     = var.location
  application_type             = var.application_insights.application_type
  workspace_id                 = module.workspace.resource_id
  local_authentication_enabled = false
  internet_ingestion_enabled   = false
  internet_query_enabled       = false
  tags                         = var.tags
}

module "workspace" {
  source  = "Azure/avm-res-operationalinsights-workspace/azurerm"
  version = "0.7.0"

  name      = var.name
  parent_id = var.parent_id
  location  = var.location
  tags      = var.tags

  log_analytics_workspace_retention_in_days               = var.retention_in_days
  log_analytics_workspace_internet_query_enabled          = tostring(var.public_network_access_for_query_enabled)
  log_analytics_workspace_internet_ingestion_enabled      = tostring(var.public_network_access_for_ingestion_enabled)
  log_analytics_workspace_daily_quota_gb                  = var.daily_quota_gb
  log_analytics_workspace_local_authentication_enabled    = var.local_authentication_enabled
  log_analytics_workspace_allow_resource_only_permissions = var.resource_only_permissions_allowed
  log_analytics_workspace_tables = {
    for key, table in var.tables : key => {
      name                    = table.name
      plan                    = table.plan
      retention_in_days       = table.retention_in_days
      total_retention_in_days = table.total_retention_in_days
    }
  }

  diagnostic_settings = var.diagnostic_settings
  lock                = var.lock
  enable_telemetry    = false
}
