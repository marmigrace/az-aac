mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.Network/virtualNetworks/example-vnet"
    }
  }
}

mock_provider "azurerm" {
  mock_resource "azurerm_network_security_group" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.Network/networkSecurityGroups/example-vnet-nsg"
    }
  }
}

variables {
  subscription_id     = "mock-subscription"
  name                = "example-vnet"
  resource_group_name = "example"
  location            = "example-region"
  address_space       = ["192.0.2.0/24"]
  subnets = {
    app     = { name = "app", address_prefixes = ["192.0.2.0/27"] }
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
      azurerm_network_security_group.this.name == "${var.name}-nsg" &&
      azurerm_network_security_group.this.tags == var.tags
    )
    error_message = "Root must build the parent ID, one NSG and the subnets."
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
      network_watcher_name                = "example-watcher"
      network_watcher_resource_group_name = "example-watcher-rg"
      storage_account_id                  = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.Storage/storageAccounts/example"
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
