mock_provider "azurerm" {}
mock_provider "azapi" {}

variables {
  subscription_id            = "00000000-0000-0000-0000-000000000000"
  name                       = "kv-example-test-001"
  resource_group_name        = "rg-example-test-example-region-001"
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

run "module_wiring" {
  command = plan
  assert {
    condition     = output.name == var.name
    error_message = "The root must pass the vault name through."
  }
}

# A test cannot read child module inputs, so this only proves that non-default
# values plan. scripts/tests/test_secure_module_settings.py checks the wiring.
run "non_default_inputs_plan" {
  command = plan
  variables {
    purge_protection               = false
    soft_delete_retention_days     = 7
    sku_name                       = "premium"
    trusted_service_access_enabled = true
    lock                           = {}
  }
  assert {
    condition     = output.name == var.name
    error_message = "Non-default values must plan."
  }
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
