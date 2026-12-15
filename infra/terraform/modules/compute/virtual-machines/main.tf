# The network owner supplies a single private interface. Read every configuration.
data "azurerm_network_interface" "attached" {
  name                = basename(var.network_interface_id)
  resource_group_name = try(split("/", var.network_interface_id)[4], "")

  lifecycle {
    postcondition {
      condition = (
        lower(self.id) == lower(var.network_interface_id) &&
        self.location == var.location &&
        length(self.ip_configuration) > 0 &&
        alltrue([for ip in self.ip_configuration :
          lower(ip.subnet_id) == lower(var.subnet_id) &&
          (ip.public_ip_address_id == null || ip.public_ip_address_id == "") &&
          # 4.81.0 omits these associations on read. The owner must inspect Azure.
          try(length(ip.load_balancer_inbound_nat_rules_ids), 0) == 0
        ])
      )
      error_message = "Use the specified interface in this region and subnet without a public IP or inbound NAT rule."
    }
  }
}

resource "azurerm_linux_virtual_machine" "this" {
  name                            = var.name
  resource_group_name             = var.resource_group_name
  location                        = var.location
  zone                            = var.zone
  size                            = var.size
  network_interface_ids           = [data.azurerm_network_interface.attached.id]
  encryption_at_host_enabled      = true
  secure_boot_enabled             = true
  vtpm_enabled                    = true
  provision_vm_agent              = true
  admin_username                  = var.admin_username
  disable_password_authentication = true
  tags                            = var.tags

  admin_ssh_key {
    username   = var.admin_username
    public_key = var.ssh_public_key
  }

  boot_diagnostics {}

  identity {
    type         = "UserAssigned"
    identity_ids = [var.identity_id]
  }

  os_disk {
    storage_account_type = "StandardSSD_LRS"
    caching              = "ReadWrite"
  }

  source_image_reference {
    publisher = "Canonical"
    offer     = "0001-com-ubuntu-server-jammy"
    sku       = "22_04-lts-gen2"
    version   = var.image_version
  }
}
