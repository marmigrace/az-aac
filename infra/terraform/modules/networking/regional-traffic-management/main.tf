resource "azurerm_lb" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  sku                 = "Standard"
  sku_tier            = "Regional"
  tags                = var.tags

  frontend_ip_configuration {
    name                          = "private"
    subnet_id                     = var.subnet_id
    private_ip_address_allocation = "Dynamic"
    private_ip_address_version    = "IPv4"
    zones                         = ["1", "2", "3"]
  }
}

resource "azurerm_lb_backend_address_pool" "servers" {
  name            = "servers"
  loadbalancer_id = azurerm_lb.this.id
}

resource "azurerm_lb_probe" "tcp" {
  name                = "tcp-443"
  loadbalancer_id     = azurerm_lb.this.id
  protocol            = "Tcp"
  port                = 443
  interval_in_seconds = 10
  number_of_probes    = 2
}

resource "azurerm_lb_rule" "tcp" {
  name                           = "tcp-443"
  loadbalancer_id                = azurerm_lb.this.id
  frontend_ip_configuration_name = azurerm_lb.this.frontend_ip_configuration[0].name
  backend_address_pool_ids       = [azurerm_lb_backend_address_pool.servers.id]
  probe_id                       = azurerm_lb_probe.tcp.id
  protocol                       = "Tcp"
  frontend_port                  = 443
  backend_port                   = 443
  floating_ip_enabled            = false
  tcp_reset_enabled              = true
}
