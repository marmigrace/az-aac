mock_provider "azurerm" {}

variables {
  name                = "auto-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "AA_STD_002_private_hybrid" {
  command = plan
  assert {
    condition     = !azurerm_automation_account.this.public_network_access_enabled
    error_message = "Prevent public access to the worker account."
  }
}

run "AA_STD_003_entra_only" {
  command = plan
  assert {
    condition     = !azurerm_automation_account.this.local_authentication_enabled
    error_message = "No local authentication for hybrid execution."
  }
}

run "basic_with_identity" {
  command = plan
  assert {
    condition     = azurerm_automation_account.this.sku_name == "Basic" && azurerm_automation_account.this.identity[0].type == "SystemAssigned"
    error_message = "Use a dedicated managed identity on the Basic account."
  }
}

run "approved_tags" {
  command = plan
  assert {
    condition     = azurerm_automation_account.this.tags == var.tags
    error_message = "Keep the approved tags on the planned resource."
  }
}

run "reject_invalid_name" {
  command = plan
  variables {
    name = "x"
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

run "reject_five_characters" {
  command = plan
  variables {
    name = "auto1"
  }
  expect_failures = [var.name]
}

run "reject_upper_bound" {
  command = plan
  variables {
    name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
  expect_failures = [var.name]
}

run "accept_six_characters" {
  command = plan
  variables {
    name = "auto01"
  }
  assert {
    condition     = azurerm_automation_account.this.name == "auto01"
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
