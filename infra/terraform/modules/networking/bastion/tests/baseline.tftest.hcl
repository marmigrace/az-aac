# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_data "azurerm_subnet" {
    defaults = {
      id               = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/AzureBastionSubnet"
      address_prefixes = ["192.0.2.0/26"]
    }
  }
}
variables {
  name                        = "bastion-test"
  resource_group_name         = "rg-example-test-001"
  location                    = "examplelocation"
  tags                        = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  virtual_network_name        = "vnet-example-test-001"
  network_resource_group_name = "rg-example-test-001"
  scale_units                 = 2
}

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_bastion_host.this.tags == var.tags
    error_message = "Apply the supplied tags to every resource that supports them."
  }
}

run "BAS_STD_001_dedicated_subnet" {
  command = plan

  assert {
    condition     = azurerm_bastion_host.this.ip_configuration[0].subnet_id == "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/AzureBastionSubnet" && data.azurerm_subnet.bastion.name == "AzureBastionSubnet"
    error_message = "Only AzureBastionSubnet is a valid target."
  }
}

run "BAS_STD_002_prefix_boundary" {
  command = plan

  assert {
    condition     = azurerm_bastion_host.this.ip_configuration[0].subnet_id == data.azurerm_subnet.bastion.id && one(data.azurerm_subnet.bastion.address_prefixes) == "192.0.2.0/26"
    error_message = "Allow the minimum size for a dedicated host."
  }
}

run "BAS_STD_005_private_native" {
  command = plan

  assert {
    condition     = azurerm_bastion_host.this.sku == "Premium" && azurerm_bastion_host.this.ip_configuration[0].public_ip_address_id == null && azurerm_bastion_host.this.tunneling_enabled && !azurerm_bastion_host.this.ip_connect_enabled
    error_message = "Keep the private native path without a public address."
  }
}

run "no_extra_features" {
  command = plan

  assert {
    condition     = !azurerm_bastion_host.this.copy_paste_enabled && !azurerm_bastion_host.this.file_copy_enabled && !azurerm_bastion_host.this.shareable_link_enabled && !azurerm_bastion_host.this.session_recording_enabled && !azurerm_bastion_host.this.kerberos_enabled
    error_message = "Reject host feature drift."
  }
}

run "upper_capacity" {
  command = plan
  variables { scale_units = 50 }
  assert {
    condition     = azurerm_bastion_host.this.scale_units == 50
    error_message = "Set the requested upper bound."
  }
}


run "BAS_STD_002_reject_small_subnet" {
  command = plan
  override_data {
    target = data.azurerm_subnet.bastion
    values = {
      id               = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/AzureBastionSubnet"
      address_prefixes = ["192.0.2.0/27"]
    }
  }
  expect_failures = [azurerm_bastion_host.this]
}

run "reject_missing_tags" {
  command = plan
  variables { tags = { owner = "test" } }
  expect_failures = [var.tags]
}

run "reject_blank_owner" {
  command = plan
  variables { tags = { owner = " ", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_duplicate_tag_case" {
  command = plan
  variables { tags = { OWNER = "other", owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_invalid_name" {
  command = plan
  variables { name = "x" }
  expect_failures = [var.name]
}

run "reject_group_path" {
  command = plan
  variables { resource_group_name = "bad/group" }
  expect_failures = [var.resource_group_name]
}

run "reject_empty_location" {
  command = plan
  variables { location = " " }
  expect_failures = [var.location]
}

run "reject_one_unit" {
  command = plan
  variables { scale_units = 1 }
  expect_failures = [var.scale_units]
}

run "reject_excess_units" {
  command = plan
  variables { scale_units = 51 }
  expect_failures = [var.scale_units]
}

run "reject_fraction" {
  command = plan
  variables { scale_units = 2.5 }
  expect_failures = [var.scale_units]
}
