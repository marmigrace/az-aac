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

module "private_endpoint" {
  source = "../../modules/networking/private-endpoint"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  subnet_id           = var.subnet_id
  target              = var.target
  private_dns_zone_id = var.private_dns_zone_id
  ownership_confirmed = var.ownership_confirmed
  tags                = var.tags
}
