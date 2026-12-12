mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  resource_group_name = "rg-example-test"
  name                = "privatelink.vaultcore.azure.net"
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
  }
}

run "example_without_links" {
  command = plan
  assert {
    condition     = output.name == var.name && length(output.virtual_network_link_ids) == 0
    error_message = "The example must create no implicit links."
  }
}

run "example_passes_named_links" {
  command = plan
  variables {
    virtual_network_links = {
      client = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-a"
    }
  }
  assert {
    condition     = output.name == var.name && toset(keys(output.virtual_network_link_ids)) == toset(keys(var.virtual_network_links))
    error_message = "The example must expose the named link from the module."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables {
    subscription_id = "invalid"
  }
  expect_failures = [var.subscription_id]
}
