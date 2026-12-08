# IDs are placeholders. The mock provider makes no Azure calls.
#
# A run named for a requirement (VNET_STD_002_...) proves it. It reads the
# planned virtual network or subnets from the Azure Verified Module outputs, or,
# for an input rule, expects the input to be rejected.
mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001"
    }
  }
}

variables {
  name          = "vnet-example-test-example-region-001"
  parent_id     = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001"
  location      = "example-region"
  address_space = ["192.0.2.0/25", "192.0.2.128/25"]
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "baseline" {
  command = plan
  assert {
    condition = (
      module.virtual_network.resource.name == var.name &&
      module.virtual_network.resource.parent_id == var.parent_id &&
      module.virtual_network.resource.location == var.location &&
      toset(module.virtual_network.resource.body.properties.addressSpace.addressPrefixes) == toset(var.address_space) &&
      module.virtual_network.resource.tags == var.tags &&
      output.name == var.name &&
      output.parent_id == var.parent_id &&
      output.location == var.location &&
      tolist(output.address_space) == var.address_space
    )
    error_message = "VNet attributes and outputs must match inputs."
  }
  assert {
    condition     = length(output.subnet_ids) == 0 && var.enable_telemetry == false && var.lock == null && length(var.diagnostic_settings) == 0
    error_message = "No subnets, telemetry, lock or diagnostic settings by default."
  }
}

run "VNET_STD_002_nsg_on_every_subnet" {
  command = plan
  variables {
    subnets = {
      app = {
        name                      = "snet-app-test-example-region-001"
        address_prefixes          = ["192.0.2.0/27"]
        network_security_group_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/networkSecurityGroups/nsg-example-test-example-region-001"
      }
      bastion = {
        name                      = "AzureBastionSubnet"
        address_prefixes          = ["192.0.2.96/27"]
        network_security_group_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/networkSecurityGroups/nsg-example-test-example-region-001"
      }
      gateway = {
        name             = "GatewaySubnet"
        address_prefixes = ["192.0.2.32/27"]
      }
      firewall = {
        name             = "AzureFirewallSubnet"
        address_prefixes = ["192.0.2.128/26"]
      }
      firewall_management = {
        name             = "AzureFirewallManagementSubnet"
        address_prefixes = ["192.0.2.192/26"]
      }
      route_server = {
        name             = "RouteServerSubnet"
        address_prefixes = ["192.0.2.64/27"]
      }
    }
  }
  assert {
    condition     = alltrue([for key in ["app", "bastion"] : module.virtual_network.subnets[key].resource.body.properties.networkSecurityGroup.id == var.subnets[key].network_security_group_id])
    error_message = "VNET-STD-002: every subnet that is not exempt must carry its network security group."
  }
  assert {
    condition     = alltrue([for key in ["gateway", "firewall", "firewall_management", "route_server"] : module.virtual_network.subnets[key].resource.body.properties.networkSecurityGroup == null])
    error_message = "VNET-STD-002: the four exempt subnets take no network security group."
  }
  assert {
    condition     = length(output.subnet_ids) == 6
    error_message = "Every subnet ID must be exposed by key."
  }
}

run "VNET_STD_003_default_outbound_off" {
  command = plan
  variables {
    subnets = {
      app = {
        name                      = "snet-app-test-example-region-001"
        address_prefixes          = ["192.0.2.0/27"]
        network_security_group_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/networkSecurityGroups/nsg-example-test-example-region-001"
      }
      gateway = {
        name             = "GatewaySubnet"
        address_prefixes = ["192.0.2.32/27"]
      }
    }
  }
  assert {
    condition     = length(module.virtual_network.subnets) == 2 && alltrue([for s in module.virtual_network.subnets : s.resource.body.properties.defaultOutboundAccess == false])
    error_message = "VNET-STD-003: default outbound access must be off on every subnet."
  }
}

run "VNET_STD_003_exception_reaches_subnet" {
  command = plan
  variables {
    subnets = {
      app = {
        name                            = "snet-app-test-example-region-001"
        address_prefixes                = ["192.0.2.0/27"]
        network_security_group_id       = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/networkSecurityGroups/nsg-example-test-example-region-001"
        default_outbound_access_enabled = true
      }
    }
  }
  assert {
    condition     = module.virtual_network.subnets["app"].resource.body.properties.defaultOutboundAccess == true
    error_message = "An explicit opt-in must reach the subnet; GR-001 policy flags it."
  }
}

run "lock_and_diagnostics" {
  command = plan
  variables {
    lock = {}
    diagnostic_settings = {
      logs = { workspace_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001" }
    }
  }
  assert {
    condition     = var.lock.kind == "CanNotDelete"
    error_message = "The lock kind must default to CanNotDelete."
  }
}

run "mock_id" {
  command = apply
  assert {
    condition     = output.id == module.virtual_network.resource_id && output.id != ""
    error_message = "The VNet ID must be exposed."
  }
}

run "VNET_STD_005_virtual_network_tagged" {
  command = plan
  assert {
    condition     = alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(module.virtual_network.resource.tags[key])) > 0, false)])
    error_message = "VNET-STD-005: the virtual network needs non-blank cost_centre, owner, environment and data_classification tags."
  }
}

run "read_only_lock_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

run "VNET_STD_002_subnet_without_nsg_rejected" {
  command = plan
  variables {
    subnets = { app = { name = "snet-app-test-example-region-001", address_prefixes = ["192.0.2.0/27"] } }
  }
  expect_failures = [var.subnets]
}

run "VNET_STD_002_bastion_without_nsg_rejected" {
  command = plan
  variables {
    subnets = { bastion = { name = "AzureBastionSubnet", address_prefixes = ["192.0.2.0/26"] } }
  }
  expect_failures = [var.subnets]
}

run "reserved_subnet_rejects_nsg" {
  command = plan
  variables {
    subnets = {
      gateway = {
        name                      = "GatewaySubnet"
        address_prefixes          = ["192.0.2.0/27"]
        network_security_group_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/networkSecurityGroups/nsg-example-test-example-region-001"
      }
    }
  }
  expect_failures = [var.subnets]
}

run "VNET_STD_002_wrong_nsg_id_type_rejected" {
  command = plan
  variables {
    subnets = { app = { name = "snet-app-test-example-region-001", address_prefixes = ["192.0.2.0/27"], network_security_group_id = "example" } }
  }
  expect_failures = [var.subnets]
}

run "subnet_bad_prefix" {
  command = plan
  variables {
    subnets = { gateway = { name = "GatewaySubnet", address_prefixes = ["192.0.2.1/27"] } }
  }
  expect_failures = [var.subnets]
}

run "subnet_no_prefix" {
  command = plan
  variables {
    subnets = { gateway = { name = "GatewaySubnet", address_prefixes = [] } }
  }
  expect_failures = [var.subnets]
}

run "duplicate_subnet_names" {
  command = plan
  variables {
    subnets = {
      a = { name = "GatewaySubnet", address_prefixes = ["192.0.2.0/27"] }
      b = { name = "GatewaySubnet", address_prefixes = ["192.0.2.32/27"] }
    }
  }
  expect_failures = [var.subnets]
}

run "invalid_name" {
  command = plan
  variables { name = "-bad" }
  expect_failures = [var.name]
}

run "blank_parent_id" {
  command = plan
  variables { parent_id = " " }
  expect_failures = [var.parent_id]
}

run "parent_id_is_not_a_group_name" {
  command = plan
  variables { parent_id = "example" }
  expect_failures = [var.parent_id]
}

run "parent_id_with_trailing_space" {
  command = plan
  variables { parent_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001 " }
  expect_failures = [var.parent_id]
}

run "blank_location" {
  command = plan
  variables { location = " " }
  expect_failures = [var.location]
}

run "invalid_prefix" {
  command = plan
  variables { address_space = ["not-cidr"] }
  expect_failures = [var.address_space]
}

run "host_bits" {
  command = plan
  variables { address_space = ["192.0.2.1/24"] }
  expect_failures = [var.address_space]
}

run "empty_prefixes" {
  command = plan
  variables { address_space = [] }
  expect_failures = [var.address_space]
}

run "null_prefix" {
  command = plan
  variables { address_space = [null] }
  expect_failures = [var.address_space]
}

run "overlap" {
  command = plan
  variables { address_space = ["192.0.2.0/24", "192.0.2.0/25"] }
  expect_failures = [var.address_space]
}

run "duplicate" {
  command = plan
  variables { address_space = ["192.0.2.0/24", "192.0.2.0/24"] }
  expect_failures = [var.address_space]
}

run "VNET_STD_005_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "VNET_STD_005_blank_tag_rejected" {
  command = plan
  variables {
    tags = {
      cost_centre         = "shared"
      owner               = "  "
      environment         = "test"
      data_classification = "internal"
    }
  }
  expect_failures = [var.tags]
}

run "VNET_STD_005_null_tag_rejected" {
  command = plan
  variables {
    tags = {
      cost_centre         = "shared"
      owner               = null
      environment         = "test"
      data_classification = "internal"
    }
  }
  expect_failures = [var.tags]
}

run "subnet_outbound_path_and_delegation" {
  command = plan
  variables {
    subnets = {
      app = {
        name                      = "snet-app-test-example-region-001"
        address_prefixes          = ["192.0.2.0/27"]
        network_security_group_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/networkSecurityGroups/nsg-example-test-example-region-001"
        route_table_id            = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/routeTables/rt-example-test-example-region-001"
        nat_gateway_id            = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/natGateways/ng-example-test-example-region-001"
        delegation                = "Microsoft.App/environments"
      }
    }
  }
  assert {
    condition = (
      module.virtual_network.subnets["app"].resource.body.properties.routeTable.id == var.subnets["app"].route_table_id &&
      module.virtual_network.subnets["app"].resource.body.properties.natGateway.id == var.subnets["app"].nat_gateway_id &&
      module.virtual_network.subnets["app"].resource.body.properties.delegations[0].properties.serviceName == var.subnets["app"].delegation
    )
    error_message = "Route table, NAT gateway and delegation must reach the subnet."
  }
}

run "encryption_and_ddos_off_by_default" {
  command = plan
  assert {
    condition     = var.encryption_enforcement == null && var.ddos_protection_plan_id == null
    error_message = "Encryption and a DDoS plan are choices the operator makes."
  }
}

run "encryption_and_ddos" {
  command = plan
  variables {
    encryption_enforcement  = "AllowUnencrypted"
    ddos_protection_plan_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/ddosProtectionPlans/example"
  }
  assert {
    condition = (
      module.virtual_network.resource.body.properties.encryption.enabled == true &&
      module.virtual_network.resource.body.properties.encryption.enforcement == "AllowUnencrypted" &&
      module.virtual_network.resource.body.properties.ddosProtectionPlan.id == var.ddos_protection_plan_id &&
      module.virtual_network.resource.body.properties.enableDdosProtection == true
    )
    error_message = "Encryption and the DDoS plan must reach the virtual network."
  }
}

run "bad_encryption_mode" {
  command = plan
  variables { encryption_enforcement = "Off" }
  expect_failures = [var.encryption_enforcement]
}

run "bad_ddos_plan_id" {
  command = plan
  variables { ddos_protection_plan_id = "example" }
  expect_failures = [var.ddos_protection_plan_id]
}

run "diagnostic_categories_and_storage_are_kept" {
  command = plan
  variables {
    diagnostic_settings = {
      logs = {
        log_categories              = ["VMProtectionAlerts"]
        log_groups                  = []
        storage_account_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Storage/storageAccounts/stexampletest001"
      }
    }
  }
  assert {
    condition = (
      var.diagnostic_settings["logs"].log_categories == toset(["VMProtectionAlerts"]) &&
      var.diagnostic_settings["logs"].storage_account_resource_id != null
    )
    error_message = "The chosen categories and storage account must not be dropped."
  }
}

run "diagnostic_categories_and_groups_rejected" {
  command = plan
  variables {
    diagnostic_settings = {
      logs = {
        log_categories        = ["VMProtectionAlerts"]
        workspace_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
      }
    }
  }
  expect_failures = [var.diagnostic_settings]
}
