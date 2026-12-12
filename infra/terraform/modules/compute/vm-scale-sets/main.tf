# Flexible mode, stateless instances. Scale-in and staged upgrades require operator review.
resource "azurerm_orchestrated_virtual_machine_scale_set" "this" {
  name                        = var.name
  resource_group_name         = var.resource_group_name
  location                    = var.location
  zones                       = var.zones
  zone_balance                = true
  platform_fault_domain_count = 1
  sku_name                    = var.size
  instances                   = var.capacity.desired
  priority                    = "Regular"
  upgrade_mode                = "Manual"
  encryption_at_host_enabled  = true
  tags                        = var.tags

  lifecycle {
    precondition {
      condition     = var.capacity.minimum >= length(var.zones)
      error_message = "Reserve at least one instance for each selected zone."
    }
  }

  network_interface {
    name    = "primary"
    primary = true
    tags    = var.tags

    ip_configuration {
      name      = "internal"
      primary   = true
      subnet_id = var.subnet_id
    }
  }

  os_profile {
    linux_configuration {
      admin_username                  = var.admin_username
      disable_password_authentication = true
      provision_vm_agent              = true

      admin_ssh_key {
        username   = var.admin_username
        public_key = var.ssh_public_key
      }
    }
  }

  # Binary health on guest loopback. The application team supplies the endpoint.
  extension {
    name                 = "application-health"
    publisher            = "Microsoft.ManagedServices"
    type                 = "ApplicationHealthLinux"
    type_handler_version = "1.0"
    settings = jsonencode({
      protocol    = "http"
      port        = 8080
      requestPath = "/health"
    })
  }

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
