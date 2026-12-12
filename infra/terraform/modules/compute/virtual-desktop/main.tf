resource "azurerm_virtual_desktop_host_pool" "this" {
  name                     = var.name
  location                 = var.location
  resource_group_name      = var.resource_group_name
  type                     = "Pooled"
  load_balancer_type       = "BreadthFirst"
  maximum_sessions_allowed = var.max_sessions
  preferred_app_group_type = "Desktop"
  public_network_access    = "Disabled"
  start_vm_on_connect      = false

  tags = var.tags
}

resource "azurerm_virtual_desktop_workspace" "this" {
  name                          = "${var.name}-ws"
  location                      = var.location
  resource_group_name           = var.resource_group_name
  public_network_access_enabled = false

  tags = var.tags
}

resource "azurerm_virtual_desktop_application_group" "this" {
  name                         = "${var.name}-desktop"
  location                     = var.location
  resource_group_name          = var.resource_group_name
  type                         = "Desktop"
  host_pool_id                 = azurerm_virtual_desktop_host_pool.this.id
  default_desktop_display_name = var.name

  tags = var.tags
}

resource "azurerm_virtual_desktop_workspace_application_group_association" "this" {
  workspace_id         = azurerm_virtual_desktop_workspace.this.id
  application_group_id = azurerm_virtual_desktop_application_group.this.id
}
