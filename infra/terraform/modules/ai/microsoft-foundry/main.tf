resource "azurerm_cognitive_account" "this" {
  name                          = var.name
  resource_group_name           = var.resource_group_name
  location                      = var.location
  kind                          = "AIServices"
  sku_name                      = "S0"
  custom_subdomain_name         = var.name
  project_management_enabled    = true
  public_network_access_enabled = false
  local_auth_enabled            = false

  identity {
    type = "SystemAssigned"
  }

  network_acls {
    default_action = "Deny"
    bypass         = "None"
  }

  tags = var.tags
}

resource "azurerm_cognitive_account_project" "this" {
  name                 = var.project_name
  cognitive_account_id = azurerm_cognitive_account.this.id
  location             = azurerm_cognitive_account.this.location

  identity {
    type = "SystemAssigned"
  }

  tags = var.tags
}

# Deployments are account children. A project is not an inference isolation boundary.
resource "azurerm_cognitive_deployment" "this" {
  count = var.model == null ? 0 : 1

  name                   = var.model.deployment_name
  cognitive_account_id   = azurerm_cognitive_account.this.id
  version_upgrade_option = "NoAutoUpgrade"
  rai_policy_name        = var.model.rai_policy_name

  model {
    format  = "OpenAI"
    name    = var.model.name
    version = var.model.version
  }

  sku {
    name     = "Standard"
    capacity = var.model.capacity
  }

  depends_on = [azurerm_cognitive_account_project.this]
}
