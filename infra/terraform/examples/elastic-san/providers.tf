provider "azurerm" {
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  features {}
}

provider "azapi" {
  skip_provider_registration = true
  subscription_id            = var.subscription_id
}
