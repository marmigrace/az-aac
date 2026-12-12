mock_provider "azapi" {}
mock_provider "azurerm" {}
mock_provider "random" {}

variables {
  subscription_id        = "mock-subscription"
  name                   = "aks-example-test-example-region-001"
  resource_group_name    = "rg-example-test-example-region-001"
  location               = "example-region"
  node_subnet_id         = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-aks-test-example-region-001"
  identity_id            = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-example-region-001"
  admin_group_object_ids = ["00000000-0000-0000-0000-000000000000"]
  outbound_type          = "userDefinedRouting"
  system_node_pool       = { vm_size = "example-size" }
  user_node_pool         = { vm_size = "example-size" }
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

# A test cannot read child module inputs, so this only proves that non-default
# values plan. scripts/tests/test_secure_module_settings.py checks the wiring.
run "non_default_inputs_plan" {
  command = plan
  variables {
    availability_zones    = ["1"]
    sku_tier              = "Premium"
    defender_workspace_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
    diagnostic_settings = {
      example = { workspace_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001" }
    }
    # enable_telemetry stays off: mock providers cannot build its resource IDs.
    lock = {}
  }
  assert {
    condition     = local.parent_id != ""
    error_message = "Non-default values must plan."
  }
}

run "module_wiring" {
  command = plan
  assert {
    condition     = local.parent_id == "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group_name}"
    error_message = "The root must build the parent ID."
  }
}

run "diagnostic_categories_and_storage_are_kept" {
  command = plan
  variables {
    diagnostic_settings = {
      example = {
        log_categories              = ["guard"]
        log_groups                  = []
        storage_account_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Storage/storageAccounts/stexampletest001"
      }
    }
  }
  assert {
    condition = (
      var.diagnostic_settings["example"].log_categories == toset(["guard"]) &&
      var.diagnostic_settings["example"].storage_account_resource_id != null
    )
    error_message = "The chosen categories and storage account must not be dropped."
  }
}

run "no_workspace_makes_no_diagnostic_setting" {
  command = plan
  assert {
    condition     = output.diagnostic_setting_name == null
    error_message = "Without a workspace the root must create no diagnostic setting."
  }
}

run "a_workspace_makes_the_audit_admin_setting" {
  command = plan
  variables {
    log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/law-example-test-example-region-001"
  }
  assert {
    condition     = output.diagnostic_setting_name == "diag-${var.name}"
    error_message = "A workspace must create one setting named for the resource."
  }
}

run "a_workspace_and_module_settings_are_refused_together" {
  command = plan
  variables {
    log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/law-example-test-example-region-001"
    diagnostic_settings = {
      example = { workspace_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/law-example-test-example-region-001" }
    }
  }
  expect_failures = [var.log_analytics_workspace_id]
}
