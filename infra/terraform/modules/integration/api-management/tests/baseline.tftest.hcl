# Synthetic identifiers only. All runs plan against the mock provider.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_api_management" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ApiManagement/service/apim-example-test"
    }
  }
}

variables {
  resource_group_name        = "rg-example"
  location                   = "example"
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-example"
  tags                       = { cost_centre = "shared", environment = "test", owner = "platform", data_classification = "internal" }
  subnet_id                  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  name                       = "apim-example-test"
  publisher_name             = "Example platform"
  publisher_email            = "platform@example.org"
}

run "APIM_STD_001_nonproduction" {
  command = plan
  assert {
    condition     = azurerm_api_management.this.sku_name == "Developer_1" && azurerm_api_management.this.tags["environment"] == "test"
    error_message = "Use one Developer unit in test."
  }
}

run "APIM_STD_001_refuse_production" {
  command = plan
  variables { tags = { cost_centre = "shared", environment = "production", owner = "platform", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "APIM_STD_002_internal_gateway" {
  command = plan
  assert {
    condition = (azurerm_api_management.this.virtual_network_type == "Internal" &&
    azurerm_api_management.this.virtual_network_configuration[0].subnet_id == var.subnet_id)
    error_message = "Keep the gateway on the supplied internal subnet."
  }
}

run "APIM_STD_002_reject_vnet_without_subnet" {
  command = plan
  variables { subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example" }
  expect_failures = [var.subnet_id]
}

run "APIM_STD_004_gateway_identity" {
  command = plan
  assert {
    condition     = azurerm_api_management.this.identity[0].type == "SystemAssigned"
    error_message = "The gateway needs its own identity."
  }
}

run "APIM_STD_006_protocols_and_ciphers" {
  command = plan
  assert {
    condition = (alltrue([for k, v in azurerm_api_management.this.security[0] : v == false if endswith(k, "_enabled")]) &&
      !azurerm_api_management.this.security[0].frontend_tls11_enabled &&
    !azurerm_api_management.this.security[0].backend_tls11_enabled)
    error_message = "Disable all legacy options on both sides of the gateway."
  }
}

run "APIM_STD_007_gateway_logs" {
  command = plan
  assert {
    condition = (azurerm_monitor_diagnostic_setting.gateway.target_resource_id == azurerm_api_management.this.id &&
      azurerm_monitor_diagnostic_setting.gateway.log_analytics_workspace_id == var.log_analytics_workspace_id &&
      one(azurerm_monitor_diagnostic_setting.gateway.enabled_log).category == "GatewayLogs" &&
    azurerm_monitor_diagnostic_setting.gateway.log_analytics_destination_type == "Dedicated")
    error_message = "Route gateway logs to the agreed workspace."
  }
}

run "APIM_STD_007_wrong_destination" {
  command = plan
  variables { log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example" }
  expect_failures = [var.log_analytics_workspace_id]
}

run "APIM_STD_011_instance_tags" {
  command = plan
  assert {
    condition     = azurerm_api_management.this.tags == var.tags
    error_message = "Tag the gateway."
  }
}

run "APIM_STD_011_blank_owner" {
  command = plan
  variables { tags = { cost_centre = "shared", environment = "test", owner = " ", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "APIM_STD_012_restrict_management" {
  command = plan
  assert {
    condition = (!azurerm_api_management.this.tenant_access[0].enabled &&
      !azurerm_api_management.this.sign_up[0].enabled &&
    azurerm_api_management.this.sign_in[0].enabled)
    error_message = "Block direct management and sign-up and require redirection to sign in."
  }
}

run "APIM_STD_048_portal_requires_sign_in" {
  command = plan
  assert {
    condition     = azurerm_api_management.this.sign_in[0].enabled
    error_message = "Redirect anonymous developer portal users to sign in."
  }
}

run "APIM_STD_049_portal_sign_up_off" {
  command = plan
  assert {
    condition     = !azurerm_api_management.this.sign_up[0].enabled
    error_message = "Turn off open sign-up to the developer portal."
  }
}

run "APIM_STD_001_name_upper_boundary" {
  command = plan
  variables { name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" }
  assert {
    condition     = length(azurerm_api_management.this.name) == 50
    error_message = "Accept the upper naming bound."
  }
}

run "APIM_STD_001_name_too_long" {
  command = plan
  variables { name = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" }
  expect_failures = [var.name]
}

run "reject_publisher_email_over_100_characters" {
  command = plan
  variables { publisher_email = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa@example.org" }
  expect_failures = [var.publisher_email]
}

run "reject_publisher_email_whitespace" {
  command = plan
  variables { publisher_email = "bad\taddress@example.org" }
  expect_failures = [var.publisher_email]
}
