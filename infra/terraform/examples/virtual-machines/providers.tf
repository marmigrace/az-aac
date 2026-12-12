provider "azurerm" {
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  features {
    virtual_machine {
      delete_os_disk_on_deletion = true
    }
  }
}
