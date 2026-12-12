# Only a mocked plan. All identifiers and hostnames are synthetic.
mock_provider "azurerm" {}

variables {
  name                = "sample-test-001"
  location            = "exampleregion"
  resource_group_name = "rg-sample-test-001"
  tags                = { "owner" : "lab", "cost_centre" : "shared", "environment" : "test", "data_classification" : "synthetic" }
  replicas            = 2
  partitions          = 1
}

run "SEA_STD_001_no_public_bypass" {
  command = plan
  assert {
    condition     = !azurerm_search_service.this.public_network_access_enabled && azurerm_search_service.this.network_rule_bypass_option == "None"
    error_message = "Reject public endpoints and trusted-service bypass."
  }
}

run "SEA_STD_003_entra_only" {
  command = plan
  assert {
    condition     = one(azurerm_search_service.this.identity).type == "SystemAssigned" && !azurerm_search_service.this.local_authentication_enabled
    error_message = "Require identity and Entra-only access."
  }
}

run "SEA_STD_004_keys_off" {
  command = plan
  assert {
    condition     = !azurerm_search_service.this.local_authentication_enabled
    error_message = "Local API keys must stay disabled."
  }
}

run "SEA_STD_007_upper_bound" {
  command = plan
  variables {
    replicas   = 3
    partitions = 3
  }
  assert {
    condition     = azurerm_search_service.this.sku == "standard" && azurerm_search_service.this.partition_count == 3 && azurerm_search_service.this.replica_count == 3 && output.search_units == 9
    error_message = "Check the candidate ceiling of nine units."
  }
}

run "SEA_STD_007_lab_floor" {
  command = plan
  variables {
    replicas   = 1
    partitions = 1
  }
  assert {
    condition     = output.search_units == 1
    error_message = "An unreplicated lab should have one unit."
  }
}

run "SEA_STD_007_invalid_replicas_0" {
  command = plan
  variables {
    replicas = 0
  }
  expect_failures = [var.replicas]
}

run "SEA_STD_007_invalid_replicas_4" {
  command = plan
  variables {
    replicas = 4
  }
  expect_failures = [var.replicas]
}

run "SEA_STD_007_invalid_partitions_1_5" {
  command = plan
  variables {
    partitions = 1.5
  }
  expect_failures = [var.partitions]
}

run "SEA_STD_007_invalid_partitions_4" {
  command = plan
  variables {
    partitions = 4
  }
  expect_failures = [var.partitions]
}

run "SEA_STD_001_invalid_name" {
  command = plan
  variables {
    name = "a--b"
  }
  expect_failures = [var.name]
}

run "GR_003_allocation" {
  command = plan
  assert {
    condition     = azurerm_search_service.this.tags == var.tags
    error_message = "Check the four allocation values."
  }
}

run "GR_003_reject_blank" {
  command = plan
  variables {
    tags = { "owner" : "  ", "cost_centre" : "shared", "environment" : "test", "data_classification" : "synthetic" }
  }
  expect_failures = [var.tags]
}

run "GR_003_reject_missing" {
  command = plan
  variables {
    tags = {}
  }
  expect_failures = [var.tags]
}

run "GR_003_reject_duplicate_case" {
  command = plan
  variables {
    tags = { "owner" : "lab", "cost_centre" : "shared", "environment" : "test", "data_classification" : "synthetic", "OWNER" : "different" }
  }
  expect_failures = [var.tags]
}
