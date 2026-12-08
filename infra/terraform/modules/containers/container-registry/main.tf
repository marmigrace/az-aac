terraform {
  required_version = ">= 1.7.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.0, < 5.0"
    }
  }
}

resource "azurerm_container_registry" "this" {
  name                          = var.name
  resource_group_name           = var.resource_group_name
  location                      = var.location
  sku                           = "Premium"
  public_network_access_enabled = false
  admin_enabled                 = false
  anonymous_pull_enabled        = false
  network_rule_bypass_option    = "None"
  tags                          = var.tags

  lifecycle {
    # Replacing or destroying the registry deletes its images.
    prevent_destroy = true
    # ForceNew in azurerm. Azure turns zone redundancy on by itself, and once it
    # reports "Enabled" the unset value (false) would replace the registry.
    ignore_changes = [zone_redundancy_enabled]
  }
}
