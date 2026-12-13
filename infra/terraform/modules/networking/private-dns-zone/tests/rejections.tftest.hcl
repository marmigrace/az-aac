mock_provider "azurerm" {}

variables {
  name                = "privatelink.blob.core.windows.net"
  resource_group_name = "rg-example-test"
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
  }
}

run "reject_public_service_domain" {
  command = plan
  variables {
    name = "blob.core.windows.net"
  }
  expect_failures = [var.name]
}

run "reject_empty_dns_label" {
  command = plan
  variables {
    name = "privatelink..core.windows.net"
  }
  expect_failures = [var.name]
}

run "reject_resource_group_id" {
  command = plan
  variables {
    resource_group_name = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test"
  }
  expect_failures = [var.resource_group_name]
}

run "reject_two_links_to_one_network_ignoring_case" {
  command = plan
  variables {
    virtual_network_links = {
      first  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-a"
      second = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/RG-EXAMPLE-TEST/providers/Microsoft.Network/virtualNetworks/VNET-EXAMPLE-A"
    }
  }
  expect_failures = [var.virtual_network_links]
}

run "reject_subnet_id" {
  command = plan
  variables {
    virtual_network_links = {
      invalid = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-a/subnets/data"
    }
  }
  expect_failures = [var.virtual_network_links]
}

run "reject_invalid_link_name" {
  command = plan
  variables {
    virtual_network_links = {
      "invalid name" = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-a"
    }
  }
  expect_failures = [var.virtual_network_links]
}

run "reject_null_network_id" {
  command = plan
  variables {
    virtual_network_links = { example = null }
  }
  expect_failures = [var.virtual_network_links]
}

run "reject_missing_tag" {
  command = plan
  variables {
    tags = { cost_centre = "shared", owner = "network", environment = "test" }
  }
  expect_failures = [var.tags]
}

run "reject_blank_tag" {
  command = plan
  variables {
    tags = { cost_centre = "shared", owner = " ", environment = "test", data_classification = "internal" }
  }
  expect_failures = [var.tags]
}
