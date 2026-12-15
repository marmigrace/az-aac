mock_provider "azurerm" {}

variables {
  name                = "apic-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "single_incremental_resource" {
  command = plan
  assert {
    condition     = azurerm_resource_group_template_deployment.this.deployment_mode == "Incremental" && length(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources) == 1 && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].type == "Microsoft.ApiCenter/services" && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].apiVersion == "2024-03-01"
    error_message = "Plan only the selected resource with its pinned API version."
  }
}

run "APIC_STD_015_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_resource_group_template_deployment.this.tags == var.tags && tomap(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].tags) == var.tags
    error_message = "Tag the deployment and the nested resource."
  }
}

run "empty_evaluation_inventory" {
  command = plan
  assert {
    condition     = length(keys(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties)) == 0 && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].location == var.location && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].name == var.name
    error_message = "No publishing content, subscriptions or user permissions belong in this template."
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

run "reject_template_expression" {
  command = plan
  variables {
    tags = {
      cost_centre         = "example"
      owner               = "platform"
      environment         = "test"
      data_classification = "public"
      extra               = "[resourceGroup().name]"
    }
  }
  expect_failures = [var.tags]
}

run "reject_invalid_deployment_name" {
  command = plan
  variables {
    name = "[expression]"
  }
  expect_failures = [var.name]
}

run "minimal_service_name" {
  command = plan
  variables {
    name = "abc"
  }
  assert {
    condition     = jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].name == "abc"
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
