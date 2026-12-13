mock_provider "azurerm" {}

variables {
  name                = "app-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  plan_name           = "asp-example-test-aue-001"
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "APP_STD_003_private_origin" {
  command = plan
  assert {
    condition     = !azurerm_linux_web_app.this.public_network_access_enabled
    error_message = "Disable direct public origin access."
  }
}

run "APP_STD_005_disable_password_publishing" {
  command = plan
  assert {
    condition     = !azurerm_linux_web_app.this.ftp_publish_basic_authentication_enabled && !azurerm_linux_web_app.this.webdeploy_publish_basic_authentication_enabled && azurerm_linux_web_app.this.site_config[0].ftps_state == "Disabled"
    error_message = "Disable FTP and both publishing passwords."
  }
}

run "APP_STD_006_per_app_identity" {
  command = plan
  assert {
    condition     = azurerm_linux_web_app.this.identity[0].type == "SystemAssigned"
    error_message = "Assign an app-specific identity."
  }
}

run "APP_STD_007_tls" {
  command = plan
  assert {
    condition     = azurerm_linux_web_app.this.site_config[0].minimum_tls_version == "1.2" && azurerm_linux_web_app.this.site_config[0].scm_minimum_tls_version == "1.2"
    error_message = "Require TLS 1.2 on both endpoints."
  }
}

run "APP_STD_008_https" {
  command = plan
  assert {
    condition     = azurerm_linux_web_app.this.https_only
    error_message = "Redirect cleartext web requests."
  }
}

run "APP_STD_009_zonal_plan" {
  command = plan
  assert {
    condition     = azurerm_service_plan.hosting.zone_balancing_enabled && azurerm_service_plan.hosting.worker_count == 3 && azurerm_service_plan.hosting.sku_name == "P1v3"
    error_message = "Keep the selected three-worker zonal Premium plan."
  }
}

run "APP_STD_016_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_linux_web_app.this.tags == var.tags && azurerm_service_plan.hosting.tags == var.tags
    error_message = "Tag both resources."
  }
}

run "integrated_code_host" {
  command = plan
  assert {
    condition     = azurerm_linux_web_app.this.site_config[0].vnet_route_all_enabled && azurerm_linux_web_app.this.virtual_network_subnet_id == var.subnet_id && azurerm_linux_web_app.this.site_config[0].application_stack[0].python_version == "3.12"
    error_message = "Keep the supplied egress subnet and Python profile."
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

run "reject_invalid_plan_name" {
  command = plan
  variables {
    plan_name = "two words"
  }
  expect_failures = [var.plan_name]
}

run "reject_invalid_subnet_id" {
  command = plan
  variables {
    subnet_id = "bad-subnet"
  }
  expect_failures = [var.subnet_id]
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

run "reject_vnet_not_subnet" {
  command = plan
  variables {
    subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001"
  }
  expect_failures = [var.subnet_id]
}

run "short_name" {
  command = plan
  variables {
    name = "app"
  }
  assert {
    condition     = azurerm_linux_web_app.this.name == "app"
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
