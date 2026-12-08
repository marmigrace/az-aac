# The mock provider makes no Azure calls.
#
# A run named for a requirement (ACR_STD_004_...) proves it. It reads the planned
# registry, or, for an input rule, expects the input to be rejected.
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

run "ACR_STD_001_premium_tier" {
  command = plan
  assert {
    condition     = azurerm_container_registry.this.sku == "Premium"
    error_message = "ACR-STD-001: use the Premium tier."
  }
}

run "ACR_STD_003_public_access_off" {
  command = plan
  assert {
    condition     = azurerm_container_registry.this.public_network_access_enabled == false
    error_message = "ACR-STD-003: public network access must be off."
  }
}

run "ACR_STD_004_admin_account_off" {
  command = plan
  assert {
    condition     = azurerm_container_registry.this.admin_enabled == false
    error_message = "ACR-STD-004: the admin account must be disabled."
  }
}

run "ACR_STD_005_anonymous_pull_off" {
  command = plan
  assert {
    condition     = azurerm_container_registry.this.anonymous_pull_enabled == false
    error_message = "ACR-STD-005: anonymous pull must be disabled."
  }
}

run "ACR_STD_008_registry_tagged" {
  command = plan
  assert {
    condition     = alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(azurerm_container_registry.this.tags[key])) > 0, false)])
    error_message = "ACR-STD-008: the registry needs non-blank cost_centre, owner, environment and data_classification tags."
  }
  assert {
    condition     = azurerm_container_registry.this.tags == var.tags
    error_message = "The registry must carry every tag supplied."
  }
}

run "trusted_services_bypass_off" {
  command = plan
  assert {
    condition     = azurerm_container_registry.this.network_rule_bypass_option == "None"
    error_message = "The trusted services bypass must stay off."
  }
}

run "ACR_STD_008_missing_tag_rejected" {
  command = plan
  variables {
    tags = { owner = "platform" }
  }
  expect_failures = [var.tags]
}

run "ACR_STD_008_blank_tag_rejected" {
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

run "ACR_STD_008_unicode_whitespace_tag_rejected" {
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

run "new_registry_leaves_zone_redundancy_to_azure" {
  command = plan
  assert {
    condition     = azurerm_container_registry.this.zone_redundancy_enabled != true
    error_message = "The module does not set zone redundancy on a new registry."
  }
}

# The next two runs share state (state_key needs Terraform 1.11 or later). The
# first stands in for an existing registry that Azure reports as zone redundant.
run "existing_registry_reports_zone_redundancy" {
  command   = apply
  state_key = "existing_registry"
  module {
    source = "./tests/zone-redundant-registry"
  }
}

run "zone_redundancy_drift_is_ignored" {
  command   = plan
  state_key = "existing_registry"
  assert {
    condition     = azurerm_container_registry.this.zone_redundancy_enabled == true
    error_message = "Zone redundancy drift must not change, and so replace, the registry."
  }
}
