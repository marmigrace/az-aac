mock_provider "azurerm" {}

variables {
  name                = "example-vnet"
  resource_group_name = "example"
  location            = "example-region"
  address_space       = ["192.0.2.0/25", "192.0.2.128/25"]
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
      azurerm_virtual_network.this.name == var.name &&
      azurerm_virtual_network.this.resource_group_name == var.resource_group_name &&
      azurerm_virtual_network.this.location == var.location &&
      tolist(azurerm_virtual_network.this.address_space) == var.address_space &&
      azurerm_virtual_network.this.tags == var.tags &&
      output.name == var.name &&
      output.resource_group_name == var.resource_group_name &&
      output.location == var.location &&
      tolist(output.address_space) == var.address_space
    )
    error_message = "VNet attributes and outputs must match inputs."
  }
}

run "mock_id" {
  command = apply
  assert {
    condition     = output.id == azurerm_virtual_network.this.id && output.id != ""
    error_message = "The VNet ID must be exposed."
  }
}

run "invalid_name" {
  command = plan
  variables { name = "-bad" }
  expect_failures = [var.name]
}

run "blank_group" {
  command = plan
  variables { resource_group_name = " " }
  expect_failures = [var.resource_group_name]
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

run "missing_tag" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "blank_tag" {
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

run "null_tag" {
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
