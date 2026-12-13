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

run "ANF_STD_004_subnet" {
  command = plan
  assert {
    condition     = azurerm_netapp_volume.protected["reports"].subnet_id == var.volume_profile.subnet_id && azurerm_netapp_volume.protected["reports"].network_features == "Standard"
    error_message = "Check the planned ANF STD 004 subnet."
  }
}

run "ANF_STD_005_host_and_root_restrictions" {
  command = plan
  assert {
    condition     = one(azurerm_netapp_volume.protected["reports"].export_policy_rule[0].allowed_clients) == "192.0.2.4/32" && !azurerm_netapp_volume.protected["reports"].export_policy_rule[0].root_access_enabled
    error_message = "Check the planned ANF STD 005 host and root restrictions."
  }
}

run "ANF_STD_007_privacy" {
  command = plan
  assert {
    condition     = azurerm_netapp_volume.protected["reports"].kerberos_enabled && azurerm_netapp_volume.protected["reports"].export_policy_rule[0].kerberos_5p_read_only_enabled && !azurerm_netapp_volume.protected["reports"].export_policy_rule[0].kerberos_5p_read_write_enabled && azurerm_netapp_volume.protected["ledger"].export_policy_rule[0].kerberos_5p_read_write_enabled && !azurerm_netapp_volume.protected["ledger"].export_policy_rule[0].unix_read_write
    error_message = "Check the planned ANF STD 007 privacy."
  }
}

run "ANF_STD_003_daily_policy" {
  command = plan
  assert {
    condition     = azurerm_netapp_backup_policy.daily[0].daily_backups_to_keep == 7 && azurerm_netapp_backup_policy.daily[0].enabled && one(azurerm_netapp_volume.protected["reports"].data_protection_backup_policy).policy_enabled
    error_message = "Check the planned ANF STD 003 daily policy."
  }
}

run "ANF_STD_014_volume_tags" {
  command = plan
  assert {
    condition     = azurerm_netapp_volume.protected["reports"].tags["owner"] == "data"
    error_message = "Check the planned ANF STD 014 volume tags."
  }
}

run "pool_only" {
  command = plan
  variables { volume_profile = null }
  assert {
    condition     = length(azurerm_netapp_volume.protected) == 0 && length(azurerm_netapp_backup_vault.protected) == 0
    error_message = "The original pool-only profile must stay available."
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

run "reject_public_access" {
  command = plan
  variables {
    volume_profile = {
      subnet_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/netapp"
      directory_review  = "example-directory"
      delegation_review = "example-delegation"
      daily_backups     = 7
      volumes = {
        reports = { quota_gib = 256, client_hosts = ["8.8.8.8/32"] }
        ledger  = { quota_gib = 512, client_hosts = ["198.51.100.10/32"], writable = true }
      }
    }
  }
  expect_failures = [var.volume_profile]
}

run "reject_no_headroom" {
  command = plan
  variables {
    volume_profile = {
      subnet_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/netapp"
      directory_review  = "example-directory"
      delegation_review = "example-delegation"
      daily_backups     = 7
      volumes = {
        reports = { quota_gib = 256, client_hosts = ["192.0.2.4/32"] }
        ledger  = { quota_gib = 2048, client_hosts = ["198.51.100.10/32"], writable = true }
      }
    }
  }
  expect_failures = [var.volume_profile]
}

run "reject_missing_review" {
  command = plan
  variables {
    volume_profile = {
      subnet_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/netapp"
      directory_review  = ""
      delegation_review = "example-delegation"
      daily_backups     = 7
      volumes = {
        reports = { quota_gib = 256, client_hosts = ["192.0.2.4/32"] }
        ledger  = { quota_gib = 512, client_hosts = ["198.51.100.10/32"], writable = true }
      }
    }
  }
  expect_failures = [var.volume_profile]
}

run "reject_retention" {
  command = plan
  variables {
    volume_profile = {
      subnet_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/netapp"
      directory_review  = "example-directory"
      delegation_review = "example-delegation"
      daily_backups     = 1
      volumes = {
        reports = { quota_gib = 256, client_hosts = ["192.0.2.4/32"] }
        ledger  = { quota_gib = 512, client_hosts = ["198.51.100.10/32"], writable = true }
      }
    }
  }
  expect_failures = [var.volume_profile]
}
