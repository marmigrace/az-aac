terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
  }
}

locals {
  # Azure reserved subnet names that cannot take a network security group.
  # Keep aligned with the GR-001 controls; see infra/policy-as-code/VNet.md.
  nsg_exempt_subnets = ["GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet"]
}

module "virtual_network" {
  source  = "Azure/avm-res-network-virtualnetwork/azurerm"
  version = "0.23.0"

  name                = var.name
  parent_id           = var.parent_id
  location            = var.location
  address_space       = toset(var.address_space)
  tags                = var.tags
  enable_telemetry    = var.enable_telemetry
  diagnostic_settings = var.diagnostic_settings
  lock                = var.lock

  encryption = var.encryption_enforcement == null ? null : {
    enabled     = true
    enforcement = var.encryption_enforcement
  }
  ddos_protection_plan = var.ddos_protection_plan_id == null ? null : {
    id     = var.ddos_protection_plan_id
    enable = true
  }

  subnets = {
    for key, subnet in var.subnets : key => {
      private_endpoint_network_policies = "Enabled"
      name                              = subnet.name
      address_prefixes                  = subnet.address_prefixes
      default_outbound_access_enabled   = subnet.default_outbound_access_enabled
      route_table                       = subnet.route_table_id == null ? null : { id = subnet.route_table_id }
      nat_gateway                       = subnet.nat_gateway_id == null ? null : { id = subnet.nat_gateway_id }
      delegations = subnet.delegation == null ? null : [{
        name               = "delegation"
        service_delegation = { name = subnet.delegation }
      }]
      # Branch on the name, not the ID, so the object stays known in a plan when
      # the NSG is created in the same run. Policy checks rely on this.
      network_security_group = contains(local.nsg_exempt_subnets, subnet.name) ? null : {
        id = subnet.network_security_group_id
      }
    }
  }
}
