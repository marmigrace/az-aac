mock_provider "azurerm" {}

variables {
  name                = "doc-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "AIS_STD_001_no_public_access" {
  command = plan
  assert {
    condition     = !azurerm_cognitive_account.this.public_network_access_enabled && azurerm_cognitive_account.this.network_acls[0].default_action == "Deny" && azurerm_cognitive_account.this.network_acls[0].bypass == null
    error_message = "Keep the account closed. Leave bypass unset: the provider rejects it for FormRecognizer, and that kind has no trusted-services bypass."
  }
}

run "AIS_STD_004_disable_keys" {
  command = plan
  assert {
    condition     = !azurerm_cognitive_account.this.local_auth_enabled && azurerm_cognitive_account.this.custom_subdomain_name == azurerm_cognitive_account.this.name
    error_message = "Use a custom subdomain and disable account keys."
  }
}

run "document_processing" {
  command = plan
  assert {
    condition     = azurerm_cognitive_account.this.kind == "FormRecognizer" && azurerm_cognitive_account.this.sku_name == "S0" && azurerm_cognitive_account.this.outbound_network_access_restricted && azurerm_cognitive_account.this.identity[0].type == "SystemAssigned"
    error_message = "Use a dedicated document service with outbound restrictions."
  }
}

run "approved_tags" {
  command = plan
  assert {
    condition     = azurerm_cognitive_account.this.tags == var.tags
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

run "reject_trailing_hyphen" {
  command = plan
  variables {
    name = "doc-example-"
  }
  expect_failures = [var.name]
}

run "accept_short_subdomain" {
  command = plan
  variables {
    name = "doc"
  }
  assert {
    condition     = azurerm_cognitive_account.this.custom_subdomain_name == "doc"
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
