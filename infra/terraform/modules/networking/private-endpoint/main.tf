terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
}

# PSC-STD-001 and PSC-STD-002. Request one registry connection.
# The registry owner approves it separately.
resource "azurerm_private_endpoint" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  subnet_id           = var.subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = var.name
    private_connection_resource_id = var.target.resource_id
    subresource_names              = ["registry"]
    is_manual_connection           = true
    request_message                = "Please review this private registry connection."
  }

  # PSC-STD-005. The existing zone and its network links stay with the DNS owner.
  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}
