# Supply the existing state account, container and unique key at approved initialisation.
terraform {
  backend "azurerm" {
    use_azuread_auth = true
  }
}
