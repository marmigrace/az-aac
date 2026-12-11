mock_provider "azurerm" {
  mock_resource "azurerm_storage_account" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Storage/storageAccounts/stexampletest001"
    }
  }
}

variables {
  subscription_id            = "00000000-0000-0000-0000-000000000000"
  name                       = "stexampletest001"
  resource_group_name        = "rg-example-test-example-region-001"
  location                   = "example-region"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net"
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

# The root outputs the account and blob service IDs.
run "account_and_blob_service_ids_are_output" {
  command = apply
  assert {
    condition     = endswith(output.id, "/providers/Microsoft.Storage/storageAccounts/stexampletest001")
    error_message = "The root must output the ID of the storage account."
  }
  assert {
    condition     = endswith(output.blob_service_id, "/storageAccounts/stexampletest001/blobServices/default")
    error_message = "The root must output the ID of the blob service."
  }
}

# A test cannot read child module inputs, so this proves only that non-default
# values apply. scripts/tests/test_secure_module_settings.py checks the wiring.
run "non_default_inputs_apply" {
  command = apply
  variables {
    account_replication_type       = "GZRS"
    soft_delete_retention_days     = 30
    version_retention_days         = 30
    trusted_service_access_enabled = true
    lock                           = { name = "lock-example" }
  }
  assert {
    condition     = output.name == var.name
    error_message = "Non-default values must apply."
  }
}

# Dropping the lock or Defender needs an approved exception.
run "exceptions_apply" {
  command = apply
  variables {
    lock                         = null
    defender_for_storage_enabled = false
  }
  assert {
    condition     = output.name == var.name
    error_message = "Explicit exceptions must apply."
  }
}
