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

module "azure_firewall" {
  source = "../../modules/networking/azure-firewall"

  name                 = var.name
  resource_group_name  = var.resource_group_name
  location             = var.location
  subnet_id            = var.subnet_id
  public_ip_address_id = var.public_ip_address_id
  firewall_policy_id   = var.firewall_policy_id
  tags                 = var.tags
}
