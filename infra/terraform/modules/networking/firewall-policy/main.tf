terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
}

# NSI-STD-014 covers the risk decision and observed behaviour as well.
# No parent or allowlist is used. Optional network rules are explicit reviewed inputs.
resource "azurerm_firewall_policy" "this" {
  name                     = var.name
  resource_group_name      = var.resource_group_name
  location                 = var.location
  tags                     = var.tags
  sku                      = "Standard"
  threat_intelligence_mode = "Deny"

  dns {
    proxy_enabled = false
  }
}
