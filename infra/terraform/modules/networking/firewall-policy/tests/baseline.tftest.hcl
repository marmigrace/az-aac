mock_provider "azurerm" {}

variables {
  name                = "afwp-example-test"
  resource_group_name = "rg-example-test"
  location            = "eastus"
  tags = {
    cost_centre         = "shared"
    owner               = "network"
    environment         = "test"
    data_classification = "internal"
    purpose             = "inspection"
  }
}

run "NSI_STD_014_alert_and_deny" {
  command = plan
  assert {
    condition = azurerm_firewall_policy.this.threat_intelligence_mode == "Deny" && (
      azurerm_firewall_policy.this.sku == "Standard" &&
      length(azurerm_firewall_policy.this.threat_intelligence_allowlist) == 0 &&
      try(length(azurerm_firewall_policy.this.base_policy_id), 0) == 0
    )
    error_message = "The Standard policy must alert and deny without a threat intelligence allowlist or parent policy."
  }
}

run "no_proxy_or_inspection_extensions" {
  command = plan
  assert {
    condition = azurerm_firewall_policy.this.dns[0].proxy_enabled == false && (
      try(length(azurerm_firewall_policy.this.dns[0].servers), 0) == 0 &&
      length(azurerm_firewall_policy.this.explicit_proxy) == 0 &&
      length(azurerm_firewall_policy.this.tls_certificate) == 0 &&
      length(azurerm_firewall_policy.this.intrusion_detection) == 0
    )
    error_message = "Leave DNS proxy off and do not configure custom resolvers, explicit proxy or Premium features."
  }
}

run "placement_and_tags" {
  command = plan
  assert {
    condition = azurerm_firewall_policy.this.name == var.name && (
      azurerm_firewall_policy.this.resource_group_name == var.resource_group_name &&
      azurerm_firewall_policy.this.location == var.location &&
      azurerm_firewall_policy.this.tags == var.tags
    )
    error_message = "Keep the selected placement and all GR-003 and additional tags."
  }
}

run "name_length_2" {
  command = plan
  variables {
    name = "aa"
  }
  assert {
    condition     = azurerm_firewall_policy.this.name == var.name
    error_message = "A supported boundary name must reach the resource."
  }
}

run "name_length_80" {
  command = plan
  variables {
    name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
  assert {
    condition     = azurerm_firewall_policy.this.name == var.name
    error_message = "A supported boundary name must reach the resource."
  }
}

run "reject_short_name" {
  command = plan
  variables {
    name = "a"
  }
  expect_failures = [var.name]
}

run "reject_long_name" {
  command = plan
  variables {
    name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
  expect_failures = [var.name]
}

run "reject_name_suffix" {
  command = plan
  variables {
    name = "name-"
  }
  expect_failures = [var.name]
}

run "reject_group_id" {
  command = plan
  variables {
    resource_group_name = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test"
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

run "reject_missing_tag" {
  command = plan
  variables {
    tags = {
      cost_centre         = "shared"
      owner               = "network"
      data_classification = "internal"
      purpose             = "inspection"
    }
  }
  expect_failures = [var.tags]
}

run "reject_blank_tag" {
  command = plan
  variables {
    tags = {
      cost_centre         = "shared"
      owner               = " "
      environment         = "test"
      data_classification = "internal"
      purpose             = "inspection"
    }
  }
  expect_failures = [var.tags]
}
