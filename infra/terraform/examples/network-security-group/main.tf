terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 4.81.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
}

module "network_security_group" {
  source = "../../modules/networking/network-security-group"

  name                = var.name
  resource_group_name = var.resource_group_name
  subnet_cidr         = var.subnet_cidr
  peer_cidrs          = var.peer_cidrs
  rules               = var.rules
  location            = var.location
  tags                = var.tags
}
