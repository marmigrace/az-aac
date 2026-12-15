provider "azurerm" {
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  features {
    api_management {
      purge_soft_delete_on_destroy = false
      recover_soft_deleted         = false
    }
  }
}
