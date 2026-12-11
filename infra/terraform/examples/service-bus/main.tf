terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.14, < 5.0"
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

module "service_bus" {
  source                     = "../../modules/integration/service-bus"
  name                       = var.name
  resource_group_name        = var.resource_group_name
  location                   = var.location
  tags                       = var.tags
  capacity                   = var.capacity
  queues                     = var.queues
  topics                     = var.topics
  role_assignments           = var.role_assignments
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  private_dns_zone_id        = var.private_dns_zone_id
  diagnostic_workspace_id    = var.diagnostic_workspace_id
  action_group_id            = var.action_group_id
  alert_thresholds           = var.alert_thresholds

  trusted_service_access_enabled = var.trusted_service_access_enabled
  lock                           = var.lock
  enable_telemetry               = var.enable_telemetry
}
