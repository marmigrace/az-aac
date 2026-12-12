mock_provider "azurerm" {}

variables {
  name                = "pep-example-test"
  resource_group_name = "rg-example-test"
  location            = "australiaeast"
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  target = {
    service     = "container-registry"
    resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.ContainerRegistry/registries/crexampletest001"
  }
  private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/privateDnsZones/privatelink.azurecr.io"
  ownership_confirmed = true
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
    purpose             = "registry"
  }
}

run "reject_conflicting_ownership" {
  command = plan
  variables {
    ownership_confirmed = false
  }
  expect_failures = [var.ownership_confirmed]
}

run "reject_unsupported_service" {
  command = plan
  variables {
    target = { service = "key-vault", resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.ContainerRegistry/registries/crexampletest001" }
  }
  expect_failures = [var.target]
}

run "reject_non_registry" {
  command = plan
  variables {
    target = { service = "container-registry", resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.KeyVault/vaults/kv-example" }
  }
  expect_failures = [var.target]
}

run "reject_registry_child" {
  command = plan
  variables {
    target = { service = "container-registry", resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.ContainerRegistry/registries/crexampletest001/replications/replica" }
  }
  expect_failures = [var.target]
}

run "reject_short_registry" {
  command = plan
  variables {
    target = { service = "container-registry", resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.ContainerRegistry/registries/acr1" }
  }
  expect_failures = [var.target]
}

run "reject_wrong_zone" {
  command = plan
  variables {
    private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net"
  }
  expect_failures = [var.private_dns_zone_id]
}

run "reject_zone_suffix" {
  command = plan
  variables {
    private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/privateDnsZones/privatelink.azurecr.io.example"
  }
  expect_failures = [var.private_dns_zone_id]
}

run "reject_network_without_subnet" {
  command = plan
  variables {
    subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example"
  }
  expect_failures = [var.subnet_id]
}

run "reject_blank_location" {
  command = plan
  variables {
    location = " "
  }
  expect_failures = [var.location]
}

run "reject_group_id" {
  command = plan
  variables {
    resource_group_name = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test"
  }
  expect_failures = [var.resource_group_name]
}

run "reject_invalid_name" {
  command = plan
  variables {
    name = "bad name"
  }
  expect_failures = [var.name]
}

run "reject_missing_tag" {
  command = plan
  variables {
    tags = { owner = "platform" }
  }
  expect_failures = [var.tags]
}

run "reject_blank_tag" {
  command = plan
  variables {
    tags = { cost_centre = "shared", owner = "  ", environment = "test", data_classification = "internal" }
  }
  expect_failures = [var.tags]
}
