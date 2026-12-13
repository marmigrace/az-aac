resource "azurerm_eventgrid_namespace" "this" {
  name                  = var.name
  resource_group_name   = var.resource_group_name
  location              = var.location
  tags                  = var.tags
  sku                   = "Standard"
  public_network_access = "Disabled"
  capacity              = var.capacity

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_eventgrid_namespace_topic" "events" {
  name                    = var.topic_name
  eventgrid_namespace_id  = azurerm_eventgrid_namespace.this.id
  event_retention_in_days = var.retention_days
}
