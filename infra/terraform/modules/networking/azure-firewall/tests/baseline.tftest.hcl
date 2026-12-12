mock_provider "azurerm" {}

variables {
  name                 = "afw-example-test"
  resource_group_name  = "rg-example-test"
  location             = "eastus"
  subnet_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-test/subnets/AzureFirewallSubnet"
  public_ip_address_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/publicIPAddresses/pip-example-test"
  firewall_policy_id   = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/firewallPolicies/afwp-example-test"
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
    purpose             = "inspection"
  }
}

run "NSI_STD_010_standard_virtual_network" {
  command = plan
  assert {
    condition = azurerm_firewall.this.sku_name == "AZFW_VNet" && azurerm_firewall.this.sku_tier == "Standard" && (
      azurerm_firewall.this.location == var.location &&
      length(azurerm_firewall.this.virtual_hub) == 0 &&
      length(azurerm_firewall.this.management_ip_configuration) == 0
    )
    error_message = "Plan one Standard virtual network firewall in the chosen region without a virtual hub or management interface."
  }
}

run "primary_configuration_and_policy" {
  command = plan
  assert {
    condition = azurerm_firewall.this.firewall_policy_id == var.firewall_policy_id && (
      length(azurerm_firewall.this.ip_configuration) == 1 &&
      azurerm_firewall.this.ip_configuration[0].name == "primary" &&
      azurerm_firewall.this.ip_configuration[0].subnet_id == var.subnet_id &&
      azurerm_firewall.this.ip_configuration[0].public_ip_address_id == var.public_ip_address_id
    )
    error_message = "Plan exactly one primary IP configuration on the supplied subnet with the supplied address and policy."
  }
}

run "placement_and_tags" {
  command = plan
  assert {
    condition = azurerm_firewall.this.name == var.name && (
      azurerm_firewall.this.resource_group_name == var.resource_group_name &&
      azurerm_firewall.this.location == var.location &&
      azurerm_firewall.this.tags == var.tags
    )
    error_message = "Keep the selected placement and all GR-003 and additional tags."
  }
}

run "name_length_1" {
  command = plan
  variables {
    name = "a"
  }
  assert {
    condition     = azurerm_firewall.this.name == var.name
    error_message = "A supported boundary name must reach the resource."
  }
}

run "name_length_80" {
  command = plan
  variables {
    name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
  assert {
    condition     = azurerm_firewall.this.name == var.name
    error_message = "A supported boundary name must reach the resource."
  }
}

run "reject_short_name" {
  command = plan
  variables {
    name = ""
  }
  expect_failures = [var.name]
}

run "reject_long_name" {
  command = plan
  variables {
    name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
  expect_failures = [var.name]
}

run "reject_name_suffix" {
  command = plan
  variables {
    name = "name-"
  }
  expect_failures = [var.name]
}

run "reject_group_id" {
  command = plan
  variables {
    resource_group_name = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test"
  }
  expect_failures = [var.resource_group_name]
}

run "reject_blank_location" {
  command = plan
  variables {
    location = " "
  }
  expect_failures = [var.location]
}

run "reject_missing_tag" {
  command = plan
  variables {
    tags = {
      cost_centre         = "shared"
      owner               = "network"
      data_classification = "internal"
      purpose             = "inspection"
    }
  }
  expect_failures = [var.tags]
}

run "reject_blank_tag" {
  command = plan
  variables {
    tags = {
      cost_centre         = "shared"
      owner               = " "
      environment         = "test"
      data_classification = "internal"
      purpose             = "inspection"
    }
  }
  expect_failures = [var.tags]
}

run "reject_workload_subnet" {
  command = plan
  variables {
    subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-test/subnets/workload"
  }
  expect_failures = [var.subnet_id]
}

run "reject_management_subnet" {
  command = plan
  variables {
    subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-test/subnets/AzureFirewallManagementSubnet"
  }
  expect_failures = [var.subnet_id]
}

run "reject_public_ip_prefix" {
  command = plan
  variables {
    public_ip_address_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/publicIPPrefixes/ipprefix"
  }
  expect_failures = [var.public_ip_address_id]
}

run "reject_firewall_as_policy" {
  command = plan
  variables {
    firewall_policy_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/azureFirewalls/afw-example-test"
  }
  expect_failures = [var.firewall_policy_id]
}

run "reject_malformed_subscription" {
  command = plan
  variables {
    firewall_policy_id = "/subscriptions/bad/resourceGroups/rg-example-test/providers/Microsoft.Network/firewallPolicies/afwp-example-test"
  }
  expect_failures = [var.firewall_policy_id]
}

run "reject_policy_query" {
  command = plan
  variables {
    firewall_policy_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/firewallPolicies/afwp-example-test?query"
  }
  expect_failures = [var.firewall_policy_id]
}
