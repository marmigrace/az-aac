# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_resource_group_template_deployment" {
    defaults = {
      output_content = "{\"workspaceId\": {\"type\": \"String\", \"value\": \"/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Chaos/workspaces/chaos-studio-test\"}}"
    }
  }
}
variables {
  name                     = "chaos-studio-test"
  resource_group_name      = "rg-example-test-001"
  location                 = "japaneast"
  tags                     = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  isolated_group_confirmed = true
}

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_resource_group_template_deployment.workspace.tags == var.tags && tomap(jsondecode(azurerm_resource_group_template_deployment.workspace.parameters_content).resourceTags.value) == var.tags && jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).resources[0].tags == "[parameters('resourceTags')]"
    error_message = "Apply the supplied tags to every resource that supports them."
  }
}

run "CHAOS_STD_009_workspace_only" {
  command = plan

  assert {
    condition     = azurerm_resource_group_template_deployment.workspace.deployment_mode == "Incremental" && length(jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).resources) == 1 && jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).resources[0].type == "Microsoft.Chaos/workspaces" && jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).resources[0].apiVersion == "2026-11-01" && jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).resources[0].location == var.location && jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).resources[0].name == var.name
    error_message = "The template must contain only a Workspace using the reviewed API."
  }
}

run "single_test_scope" {
  command = plan

  assert {
    condition     = one(jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).resources[0].properties.scopes) == "[resourceGroup().id]" && azurerm_resource_group_template_deployment.workspace.resource_group_name == var.resource_group_name
    error_message = "Restrict discovery to the deployment group."
  }
}

run "template_types_match_what_azure_stores" {
  command = plan

  assert {
    condition     = jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).parameters.resourceTags.type == "Object" && jsondecode(azurerm_resource_group_template_deployment.workspace.template_content).outputs.workspaceId.type == "String"
    error_message = "Azure returns the template types as String and Object. Write them that way, or the next plan shows a change to template_content."
  }
}

run "reject_missing_tags" {
  command = plan
  variables { tags = { owner = "test" } }
  expect_failures = [var.tags]
}

run "reject_blank_owner" {
  command = plan
  variables { tags = { owner = " ", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_duplicate_tag_case" {
  command = plan
  variables { tags = { OWNER = "other", owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_invalid_name" {
  command = plan
  variables { name = "x" }
  expect_failures = [var.name]
}

run "reject_group_path" {
  command = plan
  variables { resource_group_name = "bad/group" }
  expect_failures = [var.resource_group_name]
}

run "reject_empty_location" {
  command = plan
  variables { location = " " }
  expect_failures = [var.location]
}

run "reject_unreviewed_group" {
  command = plan
  variables { isolated_group_confirmed = false }
  expect_failures = [azurerm_resource_group_template_deployment.workspace]
}

run "reject_unsupported_region" {
  command = plan
  variables { location = "unsupportedregion" }
  expect_failures = [var.location]
}

run "reject_production" {
  command = plan
  variables { tags = { owner = "platform", cost_centre = "shared", environment = "production", data_classification = "internal" } }
  expect_failures = [var.tags]
}
