mock_provider "azurerm" {
  mock_data "azurerm_netapp_account" {
    defaults = { location = "example" }
  }
  mock_data "azurerm_subnet" {
    defaults = {
      id                        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/netapp"
      network_security_group_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/networkSecurityGroups/nsg-example"
    }
  }
}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "dataexample"
  resource_group_name = "rg-example"
  location            = "example"
  tags                = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  pool_name           = "poolexample"
  pool_size_tib       = 4
  volume_profile = {
    subnet_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/netapp"
    directory_review  = "example-directory"
    delegation_review = "example-delegation"
    daily_backups     = 7
    volumes = {
      reports = { quota_gib = 256, client_hosts = ["192.0.2.4/32"] }
      ledger  = { quota_gib = 512, client_hosts = ["198.51.100.10/32"], writable = true }
    }
  }
}

run "profile_quotas" {
  command = plan
  assert {
    condition     = output.volume_quotas_gib["reports"] == 256 && output.volume_quotas_gib["ledger"] == 512
    error_message = "Check the planned profile quotas."
  }
}

run "reject_broad_access" {
  command = plan
  variables {
    volume_profile = {
      subnet_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/netapp"
      directory_review  = "example-directory"
      delegation_review = "example-delegation"
      daily_backups     = 7
      volumes = {
        reports = { quota_gib = 256, client_hosts = ["0.0.0.0/0"] }
        ledger  = { quota_gib = 512, client_hosts = ["198.51.100.10/32"], writable = true }
      }
    }
  }
  expect_failures = [var.volume_profile]
}
