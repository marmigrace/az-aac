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

module "private_dns_zone" {
  source = "../../modules/networking/private-dns-zone"

  name                  = var.name
  resource_group_name   = var.resource_group_name
  virtual_network_links = var.virtual_network_links
  tags                  = var.tags
}
