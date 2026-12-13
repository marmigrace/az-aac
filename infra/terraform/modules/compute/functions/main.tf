resource "azurerm_service_plan" "hosting" {
  name                = var.plan_name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  os_type             = "Linux"
  sku_name            = "FC1"
}

resource "azurerm_function_app_flex_consumption" "this" {
  name                                           = var.name
  resource_group_name                            = var.resource_group_name
  location                                       = var.location
  tags                                           = var.tags
  service_plan_id                                = azurerm_service_plan.hosting.id
  virtual_network_subnet_id                      = var.subnet_id
  public_network_access_enabled                  = false
  https_only                                     = true
  webdeploy_publish_basic_authentication_enabled = false

  runtime_name           = "python"
  runtime_version        = "3.12"
  instance_memory_in_mb  = 2048
  maximum_instance_count = var.maximum_instances

  storage_container_type            = "blobContainer"
  storage_container_endpoint        = "https://${var.storage_account_name}.blob.core.windows.net/${var.container_name}"
  storage_authentication_type       = "UserAssignedIdentity"
  storage_user_assigned_identity_id = var.identity_id

  app_settings = {
    AzureWebJobsStorage__accountName               = var.storage_account_name
    AzureWebJobsStorage__credential                = "managedidentity"
    AzureWebJobsStorage__managedIdentityResourceId = var.identity_id
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [var.identity_id]
  }

  site_config {
    minimum_tls_version      = "1.2"
    scm_minimum_tls_version  = "1.2"
    remote_debugging_enabled = false
  }
}
