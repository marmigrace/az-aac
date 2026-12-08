mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001"
    }
  }
}

mock_provider "azurerm" {
  mock_resource "azurerm_network_security_group" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/networkSecurityGroups/nsg-example-test-example-region-001"
    }
  }
}

variables {
  subscription_id     = "mock-subscription"
  name                = "vnet-example-test-example-region-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  address_space       = ["192.0.2.0/24"]
  subnets = {
    app     = { name = "snet-app-test-example-region-001", address_prefixes = ["192.0.2.0/27"] }
    gateway = { name = "GatewaySubnet", address_prefixes = ["192.0.2.32/27"] }
  }
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "module_wiring" {
  command = apply
  assert {
    condition = (
      output.name == var.name &&
      output.parent_id == "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group_name}" &&
      length(output.subnet_ids) == 2 &&
      azurerm_network_security_group.this.name == "nsg-${trimprefix(var.name, "vnet-")}" &&
      azurerm_network_security_group.this.tags == var.tags
    )
    error_message = "Root must build the parent ID, one NSG and the subnets."
  }
}

run "nsg_name_without_vnet_prefix" {
  command = plan
  variables { name = "hub" }
  assert {
    condition     = azurerm_network_security_group.this.name == "nsg-hub"
    error_message = "A name without the vnet- prefix is used whole."
  }
}

run "no_flow_log_by_default" {
  command = plan
  assert {
    condition     = length(azurerm_network_watcher_flow_log.this) == 0
    error_message = "A flow log needs a storage account the operator chooses."
  }
}

run "flow_log" {
  command = apply
  variables {
    flow_log = {
      network_watcher_name                = "nw-example-test-example-region-001"
      network_watcher_resource_group_name = "rg-network-test-example-region-001"
      storage_account_id                  = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Storage/storageAccounts/stexampletest001"
      retention_days                      = 30
    }
  }
  assert {
    condition = (
      azurerm_network_watcher_flow_log.this[0].target_resource_id == output.id &&
      azurerm_network_watcher_flow_log.this[0].enabled == true &&
      azurerm_network_watcher_flow_log.this[0].retention_policy[0].days == 30 &&
      length(azurerm_network_watcher_flow_log.this[0].traffic_analytics) == 0
    )
    error_message = "The flow log must target this network with the chosen retention."
  }
}

run "bastion_subnet_rejected" {
  command = plan
  variables {
    subnets = { bastion = { name = "AzureBastionSubnet", address_prefixes = ["192.0.2.64/26"] } }
  }
  expect_failures = [var.subnets]
}
