mock_provider "azurerm" {}

variables {
  name                = "appcfg-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  retention_days      = 7
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "APPCFG_STD_001_retention" {
  command = plan
  assert {
    condition     = azurerm_app_configuration.this.sku == "standard" && azurerm_app_configuration.this.soft_delete_retention_days == 7
    error_message = "Set the selected retention on the Standard store."
  }
}

run "APPCFG_STD_002_purge_protection" {
  command = plan
  assert {
    condition     = azurerm_app_configuration.this.purge_protection_enabled
    error_message = "Keep purge protection on."
  }
}

run "APPCFG_STD_004_no_public_access" {
  command = plan
  assert {
    condition     = azurerm_app_configuration.this.public_network_access == "Disabled" && !azurerm_app_configuration.this.data_plane_proxy_private_link_delegation_enabled
    error_message = "Do not expose a public or delegated proxy path."
  }
}

run "APPCFG_STD_006_disable_keys" {
  command = plan
  assert {
    condition     = !azurerm_app_configuration.this.local_auth_enabled && azurerm_app_configuration.this.data_plane_proxy_authentication_mode == "Pass-through"
    error_message = "Require the caller identity."
  }
}

run "APPCFG_STD_018_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_app_configuration.this.tags == var.tags
    error_message = "Tag this store at creation."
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

run "reject_invalid_retention_days" {
  command = plan
  variables {
    retention_days = 8
  }
  expect_failures = [var.retention_days]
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

run "reject_zero_retention" {
  command = plan
  variables {
    retention_days = 0
  }
  expect_failures = [var.retention_days]
}

run "reject_partial_day" {
  command = plan
  variables {
    retention_days = 2.5
  }
  expect_failures = [var.retention_days]
}

run "one_day_recovery_window" {
  command = plan
  variables {
    retention_days = 1
  }
  assert {
    condition     = azurerm_app_configuration.this.soft_delete_retention_days == 1
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
