terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
}

# HUB-STD-005. Both workload subnets route the opposite prefix through
# the same appliance. Neither table belongs on the appliance subnet.
resource "azurerm_route_table" "this" {
  for_each                      = var.spokes
  name                          = each.value.name
  resource_group_name           = each.value.resource_group_name
  location                      = var.location
  tags                          = var.tags
  bgp_route_propagation_enabled = false

  route {
    name                   = each.key == "source" ? "to-destination" : "to-source"
    address_prefix         = var.spokes[each.key == "source" ? "destination" : "source"].subnet_cidr
    next_hop_type          = "VirtualAppliance"
    next_hop_in_ip_address = var.next_hop_ip_address
  }
}
