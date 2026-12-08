mock_provider "azurerm" {}

variables {
  name                = "crexampletestaustraliaeast001"
  resource_group_name = "rg-example-test-australiaeast-001"
  location            = "australiaeast"
  tags = {
    cost_centre         = "shared"
    owner               = "platform"
    environment         = "test"
    data_classification = "internal"
  }
}

run "secure_baseline" {
  command = plan
  assert {
    condition = (
      azurerm_container_registry.this.sku == "Premium" &&
      !azurerm_container_registry.this.public_network_access_enabled &&
      !azurerm_container_registry.this.admin_enabled &&
      !azurerm_container_registry.this.anonymous_pull_enabled &&
      azurerm_container_registry.this.network_rule_bypass_option == "None" &&
      azurerm_container_registry.this.tags == var.tags
    )
    error_message = "Registry security defaults must remain in force."
  }
}

run "reject_missing_tag" {
  command = plan
  variables {
    tags = { owner = "platform" }
  }
  expect_failures = [var.tags]
}

run "reject_blank_tag" {
  command = plan
  variables {
    tags = {
      cost_centre         = " "
      owner               = "platform"
      environment         = "test"
      data_classification = "internal"
    }
  }
  expect_failures = [var.tags]
}

run "reject_unicode_whitespace_tag" {
  command = plan
  variables {
    tags = {
      cost_centre         = "shared"
      owner               = "\t\n\u000b\u000c\r \u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
      environment         = "test"
      data_classification = "internal"
    }
  }
  expect_failures = [var.tags]
}

run "accept_nonblank_whitespace_boundaries" {
  command = plan
  variables {
    tags = {
      cost_centre         = " \tshared\u00a0"
      owner               = "team name"
      environment         = "\u200b"
      data_classification = "\u001c"
    }
  }
}

run "reject_invalid_name" {
  command = plan
  variables {
    name = "bad-name"
  }
  expect_failures = [var.name]
}

run "reject_blank_resource_group" {
  command = plan
  variables {
    resource_group_name = " "
  }
  expect_failures = [var.resource_group_name]
}

run "reject_blank_location" {
  command = plan
  variables {
    location = " "
  }
  expect_failures = [var.location]
}
