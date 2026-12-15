provider "azurerm" {
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  features {
    template_deployment {
      delete_nested_items_during_deletion = false
    }
  }
}
