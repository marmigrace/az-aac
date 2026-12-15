# The network owner supplies an isolated subnet with controlled outbound access.
locals {
  host_count = var.host == null ? 0 : 1
  ingress = var.host == null ? {} : {
    admin    = { priority = 100, source = var.host.admin_cidr, port = "22" }
    database = { priority = 110, source = var.host.client_cidr, port = var.host.engine == "oracle" ? "1521" : "1433" }
  }
}

resource "azurerm_network_security_group" "host" {
  count               = local.host_count
  name                = "nsg-${var.host.name}"
  resource_group_name = var.host.resource_group_name
  location            = var.host.location
  tags                = var.tags

  dynamic "security_rule" {
    for_each = local.ingress
    content {
      name                       = security_rule.key
      priority                   = security_rule.value.priority
      direction                  = "Inbound"
      access                     = "Allow"
      protocol                   = "Tcp"
      source_port_range          = "*"
      destination_port_range     = security_rule.value.port
      source_address_prefix      = security_rule.value.source
      destination_address_prefix = "*"
    }
  }
  security_rule {
    name                       = "deny-other-inbound"
    priority                   = 120
    direction                  = "Inbound"
    access                     = "Deny"
    protocol                   = "*"
    source_port_range          = "*"
    destination_port_range     = "*"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }
}

resource "azurerm_network_interface" "host" {
  count               = local.host_count
  name                = "nic-${var.host.name}"
  location            = var.host.location
  resource_group_name = var.host.resource_group_name
  tags                = var.tags

  ip_configuration {
    name                          = "private"
    subnet_id                     = var.host.subnet_id
    private_ip_address_allocation = "Dynamic"
  }
}

resource "azurerm_network_interface_security_group_association" "host" {
  count                     = local.host_count
  network_interface_id      = azurerm_network_interface.host[0].id
  network_security_group_id = azurerm_network_security_group.host[0].id
}

resource "azurerm_linux_virtual_machine" "host" {
  count                           = local.host_count
  name                            = var.host.name
  resource_group_name             = var.host.resource_group_name
  location                        = var.host.location
  zone                            = var.host.zone
  size                            = var.host.size
  source_image_id                 = var.host.image_version_id
  network_interface_ids           = [azurerm_network_interface.host[0].id]
  admin_username                  = var.host.admin_username
  disable_password_authentication = true
  secure_boot_enabled             = true
  vtpm_enabled                    = true
  encryption_at_host_enabled      = true
  tags                            = var.tags

  admin_ssh_key {
    username   = var.host.admin_username
    public_key = var.host.ssh_public_key
  }
  identity {
    type         = "UserAssigned"
    identity_ids = [var.host.identity_id]
  }
  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "Premium_LRS"
  }
  boot_diagnostics {}

  depends_on = [azurerm_network_interface_security_group_association.host]
}

resource "azurerm_managed_disk" "host" {
  for_each                      = var.host == null ? {} : { data = var.host.data_disk_gib, log = var.host.log_disk_gib }
  name                          = "${var.host.name}-${each.key}"
  location                      = var.host.location
  resource_group_name           = var.host.resource_group_name
  zone                          = var.host.zone
  storage_account_type          = "Premium_LRS"
  create_option                 = "Empty"
  disk_size_gb                  = each.value
  public_network_access_enabled = false
  network_access_policy         = "DenyAll"
  tags                          = var.tags

  lifecycle {
    prevent_destroy = true
  }
}

resource "azurerm_virtual_machine_data_disk_attachment" "host" {
  for_each           = azurerm_managed_disk.host
  managed_disk_id    = each.value.id
  virtual_machine_id = azurerm_linux_virtual_machine.host[0].id
  lun                = each.key == "data" ? 0 : 1
  caching            = "None"
}
