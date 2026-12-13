mock_provider "azurerm" {}

variables {
  name                = "batchexampletst001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "BT_STD_001_no_public_access" {
  command = plan
  assert {
    condition     = !azurerm_batch_account.this.public_network_access_enabled
    error_message = "Deny public Batch access."
  }
}

run "BT_STD_004_entra_only" {
  command = plan
  assert {
    condition     = azurerm_batch_account.this.allowed_authentication_modes == toset(["AAD"])
    error_message = "Do not admit shared keys or task tokens."
  }
}

run "service_allocated" {
  command = plan
  assert {
    condition     = azurerm_batch_account.this.pool_allocation_mode == "BatchService" && azurerm_batch_account.this.identity[0].type == "SystemAssigned"
    error_message = "Use service allocation and a dedicated account identity."
  }
}

run "approved_tags" {
  command = plan
  assert {
    condition     = azurerm_batch_account.this.tags == var.tags
    error_message = "Keep the approved tags on the planned resource."
  }
}

run "reject_invalid_name" {
  command = plan
  variables {
    name = "bad-name"
  }
  expect_failures = [var.name]
}

run "reject_invalid_resource_group_name" {
  command = plan
  variables {
    resource_group_name = "group."
  }
  expect_failures = [var.resource_group_name]
}

run "reject_invalid_location" {
  command = plan
  variables {
    location = "two words"
  }
  expect_failures = [var.location]
}

run "reject_invalid_tags" {
  command = plan
  variables {
    tags = {
      cost_centre         = "example"
      owner               = " "
      environment         = "test"
      data_classification = "public"
    }
  }
  expect_failures = [var.tags]
}

run "reject_missing_cost_tag" {
  command = plan
  variables {
    tags = {
      owner               = "platform"
      environment         = "test"
      data_classification = "public"
    }
  }
  expect_failures = [var.tags]
}

run "reject_duplicate_owner_tag" {
  command = plan
  variables {
    tags = {
      cost_centre         = "example"
      owner               = "platform"
      environment         = "test"
      data_classification = "public"
      OWNER               = "another-team"
    }
  }
  expect_failures = [var.tags]
}

run "reject_invalid_tag_key" {
  command = plan
  variables {
    tags = {
      cost_centre         = "example"
      owner               = "platform"
      environment         = "test"
      data_classification = "public"
      "team/name"         = "network"
    }
  }
  expect_failures = [var.tags]
}

run "reject_25_characters" {
  command = plan
  variables {
    name = "aaaaaaaaaaaaaaaaaaaaaaaaa"
  }
  expect_failures = [var.name]
}

run "accept_24_characters" {
  command = plan
  variables {
    name = "aaaaaaaaaaaaaaaaaaaaaaaa"
  }
  assert {
    condition     = azurerm_batch_account.this.name == "aaaaaaaaaaaaaaaaaaaaaaaa"
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
