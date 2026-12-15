mock_provider "azurerm" {}

variables {
  name                 = "func-example-test-aue-001"
  resource_group_name  = "rg-example-test-aue-001"
  location             = "australiaeast"
  plan_name            = "asp-flex-test-aue-001"
  subnet_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
  identity_id          = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-aue-001"
  storage_account_name = "stexampletestaue001"
  container_name       = "packages"
  maximum_instances    = 40
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "FUNC_STD_007_tls" {
  command = plan
  assert {
    condition     = azurerm_function_app_flex_consumption.this.https_only && azurerm_function_app_flex_consumption.this.site_config[0].minimum_tls_version == "1.2" && azurerm_function_app_flex_consumption.this.site_config[0].scm_minimum_tls_version == "1.2"
    error_message = "Use HTTPS with a TLS 1.2 minimum."
  }
}

run "FUNC_STD_016_flex_plan" {
  command = plan
  assert {
    condition     = azurerm_service_plan.hosting.sku_name == "FC1" && azurerm_service_plan.hosting.os_type == "Linux" && azurerm_function_app_flex_consumption.this.runtime_name == "python" && azurerm_function_app_flex_consumption.this.runtime_version == "3.12"
    error_message = "Use Linux Flex with the selected Python version."
  }
}

run "FUNC_STD_018_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_function_app_flex_consumption.this.tags == var.tags && azurerm_service_plan.hosting.tags == var.tags
    error_message = "Tag the app and plan."
  }
}

run "identity_for_host_and_package" {
  command = plan
  assert {
    condition     = azurerm_function_app_flex_consumption.this.identity[0].type == "UserAssigned" && contains(azurerm_function_app_flex_consumption.this.identity[0].identity_ids, var.identity_id) && azurerm_function_app_flex_consumption.this.storage_authentication_type == "UserAssignedIdentity" && azurerm_function_app_flex_consumption.this.storage_user_assigned_identity_id == var.identity_id && azurerm_function_app_flex_consumption.this.app_settings.AzureWebJobsStorage__managedIdentityResourceId == var.identity_id && azurerm_function_app_flex_consumption.this.app_settings.AzureWebJobsStorage__credential == "managedidentity"
    error_message = "Use one existing identity for host storage and deployment."
  }
}

run "storage_endpoint" {
  command = plan
  assert {
    condition     = azurerm_function_app_flex_consumption.this.storage_container_endpoint == "https://stexampletestaue001.blob.core.windows.net/packages" && azurerm_function_app_flex_consumption.this.app_settings.AzureWebJobsStorage__accountName == "stexampletestaue001"
    error_message = "Use the dedicated host account and package container."
  }
}

run "private_function" {
  command = plan
  assert {
    condition     = !azurerm_function_app_flex_consumption.this.public_network_access_enabled && !azurerm_function_app_flex_consumption.this.webdeploy_publish_basic_authentication_enabled && azurerm_function_app_flex_consumption.this.virtual_network_subnet_id == var.subnet_id
    error_message = "Use the supplied subnet and disable public access and basic publishing."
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

run "reject_invalid_identity_id" {
  command = plan
  variables {
    identity_id = "bad-identity"
  }
  expect_failures = [var.identity_id]
}

run "reject_invalid_storage_account_name" {
  command = plan
  variables {
    storage_account_name = "not-a-store"
  }
  expect_failures = [var.storage_account_name]
}

run "reject_invalid_container_name" {
  command = plan
  variables {
    container_name = "bad--container"
  }
  expect_failures = [var.container_name]
}

run "reject_invalid_maximum_instances" {
  command = plan
  variables {
    maximum_instances = 39
  }
  expect_failures = [var.maximum_instances]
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

run "reject_excess_capacity" {
  command = plan
  variables {
    maximum_instances = 1001
  }
  expect_failures = [var.maximum_instances]
}

run "reject_fractional_capacity" {
  command = plan
  variables {
    maximum_instances = 40.5
  }
  expect_failures = [var.maximum_instances]
}

run "reject_container_path" {
  command = plan
  variables {
    container_name = "packages/code"
  }
  expect_failures = [var.container_name]
}

run "capacity_ceiling" {
  command = plan
  variables {
    maximum_instances = 1000
  }
  assert {
    condition     = azurerm_function_app_flex_consumption.this.maximum_instance_count == 1000
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
