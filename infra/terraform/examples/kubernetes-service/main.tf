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

locals {
  parent_id = "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group_name}"
}

module "kubernetes_service" {
  source                 = "../../modules/containers/kubernetes-service"
  name                   = var.name
  parent_id              = local.parent_id
  location               = var.location
  tags                   = var.tags
  node_subnet_id         = var.node_subnet_id
  identity_id            = var.identity_id
  admin_group_object_ids = var.admin_group_object_ids
  outbound_type          = var.outbound_type
  system_node_pool       = var.system_node_pool
  user_node_pool         = var.user_node_pool

  availability_zones    = var.availability_zones
  sku_tier              = var.sku_tier
  defender_workspace_id = var.defender_workspace_id
  diagnostic_settings   = var.diagnostic_settings
  lock                  = var.lock
  enable_telemetry      = var.enable_telemetry
}

# The cluster audit log setting. It is created only when a workspace is given, and it
# sends the admin audit events to a resource-specific table (AKSAuditAdmin).
module "diagnostic_setting" {
  count  = var.log_analytics_workspace_id == null ? 0 : 1
  source = "../../modules/management/diagnostic-setting"

  enabled                        = true
  name                           = "diag-${var.name}"
  resource_id                    = module.kubernetes_service.id
  workspace_id                   = var.log_analytics_workspace_id
  log_categories                 = ["kube-audit-admin"]
  log_analytics_destination_type = "Dedicated"
}
