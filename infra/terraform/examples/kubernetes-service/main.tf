terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
  }
}

provider "azapi" {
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
