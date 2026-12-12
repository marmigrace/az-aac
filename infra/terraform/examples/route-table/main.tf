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

module "route_table" {
  source = "../../modules/networking/route-table"

  spokes              = var.spokes
  next_hop_ip_address = var.next_hop_ip_address
  location            = var.location
  tags                = var.tags
}
