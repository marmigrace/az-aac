terraform {
  required_version = ">= 1.7.0"
  # Partial block: supply the coordinates with -backend-config at init.
  backend "azurerm" {}
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

module "registry" {
  source              = "../../modules/containers/container-registry"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}

output "registry_id" {
  value = module.registry.id
}

output "login_server" {
  value = module.registry.login_server
}
