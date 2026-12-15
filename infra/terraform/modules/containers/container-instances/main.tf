# The two external reviews must precede the first live test. This module cannot
# authenticate an approval, enable bypass or change the registry.
resource "azurerm_container_group" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  os_type             = "Linux"
  ip_address_type     = "Private"
  subnet_ids          = [var.subnet_id]
  restart_policy      = "Never"
  tags                = var.tags

  lifecycle {
    precondition {
      condition     = length(trimspace(var.bypass_approval_reference)) > 0
      error_message = "Stop until the security owner supplies the exception reference."
    }

    precondition {
      condition     = length(trimspace(var.support_reference)) > 0
      error_message = "Stop until the platform owner records the reviewed support path for this combination."
    }
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [var.identity_id]
  }

  image_registry_credential {
    server                    = var.registry_server
    user_assigned_identity_id = var.identity_id
  }

  # Private ipAddress needs a port list. The job must not listen on this port.
  # The subnet owner denies inbound traffic, including from the virtual network.
  exposed_port = [{ port = 443, protocol = "TCP" }]

  container {
    name   = "job"
    image  = "${var.registry_server}/${var.repository}@${var.image_digest}"
    cpu    = 1
    memory = 1.5

    ports {
      port     = 443
      protocol = "TCP"
    }
  }
}
