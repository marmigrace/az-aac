provider "azurerm" {
  features {
    template_deployment {
      delete_nested_items_during_deletion = false
    }
  }
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
}
