# IDs are placeholders. Mock providers make no Azure calls.
mock_provider "azurerm" {}
mock_provider "azapi" {}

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

run "tagged_private_endpoint_with_dns" {
  command = plan
  assert {
    condition     = local.private_endpoints["vault"].name == "pep-${var.name}" && local.private_endpoints["vault"].subnet_resource_id == var.private_endpoint_subnet_id && one(local.private_endpoints["vault"].private_dns_zone_resource_ids) == var.private_dns_zone_id && local.private_endpoints["vault"].tags["owner"] == "team"
    error_message = "The private endpoint is pep-<name> and uses the subnet, DNS zone and tags supplied."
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

run "missing_tag" {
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
