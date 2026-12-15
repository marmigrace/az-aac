# IDs are placeholders. Mock providers make no Azure calls.
#
# The Azure Verified Module outputs its private endpoint but not the vault's
# settings, so a terraform test cannot assert the vault itself. Runs named
# KV_STD_... assert only what the module outputs. The vault settings for
# KV-STD-002, 003, 004, 005 and 007 are asserted on the planned vault by
# infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py.
mock_provider "azurerm" {}
mock_provider "azapi" {
  mock_resource "azapi_resource" {
    defaults = {
      id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.KeyVault/vaults/kv-example-test-001"
      output = {
        properties = {
          vaultUri          = "https://kv-example-test-001.vault.azure.net/"
          networkInterfaces = [{ id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/networkInterfaces/nic-mock" }]
          customDnsConfigs  = []
        }
      }
    }
  }
  mock_data "azapi_resource" {
    defaults = {
      output = { private_ip_address = "192.0.2.4" }
    }
  }
}

variables {
  name                       = "kv-example-test-001"
  parent_id                  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001"
  location                   = "example-region"
  tenant_id                  = "00000000-0000-0000-0000-000000000000"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.vaultcore.azure.net"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "secure_defaults" {
  command = plan
  assert {
    condition     = var.purge_protection == true && var.soft_delete_retention_days == 90 && var.sku_name == "standard" && var.enable_telemetry == false
    error_message = "Purge protection on, 90 days, standard and no telemetry."
  }
  assert {
    condition     = local.network_acls.default_action == "Deny" && local.network_acls.bypass == "None"
    error_message = "Network rules deny by default with no trusted-services bypass."
  }
}

run "KV_STD_002_private_endpoint_with_private_dns" {
  command = apply
  assert {
    condition     = length(module.vault.private_endpoints) == 1
    error_message = "KV-STD-002: expected exactly one private endpoint."
  }
  assert {
    condition     = alltrue([for pe in values(module.vault.private_endpoints) : pe.subnet_id == var.private_endpoint_subnet_id && contains(pe.private_service_connection[0].subresource_names, "vault")])
    error_message = "KV-STD-002: the private endpoint must connect to the vault from the subnet supplied."
  }
  assert {
    condition     = alltrue([for pe in values(module.vault.private_endpoints) : try(contains(pe.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id), false)])
    error_message = "KV-STD-002: the private endpoint must register in the private DNS zone supplied."
  }
}

run "KV_STD_012_private_endpoint_targets_this_vault" {
  command = apply
  assert {
    condition     = length(module.vault.private_endpoints) == 1 && alltrue([for pe in values(module.vault.private_endpoints) : pe.private_service_connection[0].private_connection_resource_id == module.vault.resource_id])
    error_message = "KV-STD-012: the private service connection must target the vault this module creates."
  }
  assert {
    condition     = alltrue([for pe in values(module.vault.private_endpoints) : pe.private_service_connection[0].is_manual_connection == false])
    error_message = "KV-STD-012: the connection must be automatic, so it needs no manual approval."
  }
}

run "KV_STD_007_private_endpoint_tagged" {
  command = apply
  assert {
    condition     = length(module.vault.private_endpoints) == 1 && alltrue([for pe in values(module.vault.private_endpoints) : alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(pe.tags[key])) > 0, false)])])
    error_message = "KV-STD-007: the private endpoint needs non-blank cost_centre, owner, environment and data_classification tags."
  }
}

run "throwaway_test_settings_plan" {
  command = plan
  variables {
    purge_protection               = false
    soft_delete_retention_days     = 7
    sku_name                       = "premium"
    trusted_service_access_enabled = true
    lock                           = {}
    diagnostic_settings = {
      audit = { workspace_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001" }
    }
  }
  assert {
    condition     = output.name == var.name && local.network_acls.bypass == "AzureServices"
    error_message = "Non-default values must plan."
  }
}

run "name_too_long" {
  command = plan
  variables { name = "kv-example-test-region-001" }
  expect_failures = [var.name]
}

run "name_with_double_hyphen" {
  command = plan
  variables { name = "kv--example" }
  expect_failures = [var.name]
}

run "KV_STD_007_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "unknown_sku_rejected" {
  command = plan
  variables { sku_name = "basic" }
  expect_failures = [var.sku_name]
}

run "retention_below_limit" {
  command = plan
  variables { soft_delete_retention_days = 6 }
  expect_failures = [var.soft_delete_retention_days]
}

run "retention_above_limit" {
  command = plan
  variables { soft_delete_retention_days = 91 }
  expect_failures = [var.soft_delete_retention_days]
}

run "resource_group_name_is_not_an_id" {
  command = plan
  variables { parent_id = "rg-example-test-example-region-001" }
  expect_failures = [var.parent_id]
}

run "read_only_lock_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

run "diagnostic_categories_and_storage_are_kept" {
  command = plan
  variables {
    diagnostic_settings = {
      audit = {
        log_categories              = ["AuditEvent"]
        log_groups                  = []
        storage_account_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Storage/storageAccounts/stexampletest001"
      }
    }
  }
  assert {
    condition = (
      var.diagnostic_settings["audit"].log_categories == toset(["AuditEvent"]) &&
      var.diagnostic_settings["audit"].storage_account_resource_id != null
    )
    error_message = "The chosen categories and storage account must not be dropped."
  }
}

run "diagnostic_categories_and_groups_rejected" {
  command = plan
  variables {
    diagnostic_settings = {
      audit = {
        log_categories        = ["AuditEvent"]
        workspace_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
      }
    }
  }
  expect_failures = [var.diagnostic_settings]
}
