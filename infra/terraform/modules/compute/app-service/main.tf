resource "azurerm_service_plan" "hosting" {
  name                   = var.plan_name
  resource_group_name    = var.resource_group_name
  location               = var.location
  tags                   = var.tags
  os_type                = "Linux"
  sku_name               = "P1v3"
  worker_count           = 3
  zone_balancing_enabled = true
}

resource "azurerm_linux_web_app" "this" {
  name                                           = var.name
  resource_group_name                            = var.resource_group_name
  location                                       = var.location
  tags                                           = var.tags
  service_plan_id                                = azurerm_service_plan.hosting.id
  virtual_network_subnet_id                      = var.subnet_id
  public_network_access_enabled                  = false
  https_only                                     = true
  webdeploy_publish_basic_authentication_enabled = false
  ftp_publish_basic_authentication_enabled       = false

  identity {
    type = "SystemAssigned"
  }

  site_config {
    minimum_tls_version      = "1.2"
    scm_minimum_tls_version  = "1.2"
    remote_debugging_enabled = false
    always_on                = true
    ftps_state               = "Disabled"
    vnet_route_all_enabled   = true

    application_stack {
      python_version = "3.12"
    }
  }
}
