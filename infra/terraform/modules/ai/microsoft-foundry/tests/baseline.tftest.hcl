# Only a mocked plan. All identifiers and hostnames are synthetic.
mock_provider "azurerm" {}

variables {
  name                = "sample-test-001"
  location            = "exampleregion"
  resource_group_name = "rg-sample-test-001"
  tags                = { "owner" : "lab", "cost_centre" : "shared", "environment" : "test", "data_classification" : "synthetic" }
  project_name        = "consumer"
}

run "FND_STD_001_private_account" {
  command = plan
  assert {
    condition     = !azurerm_cognitive_account.this.public_network_access_enabled && one(azurerm_cognitive_account.this.network_acls).default_action == "Deny" && one(azurerm_cognitive_account.this.network_acls).bypass == "None"
    error_message = "Block public and trusted-service bypass."
  }
}

run "FND_STD_004_identity" {
  command = plan
  assert {
    condition     = !azurerm_cognitive_account.this.local_auth_enabled && one(azurerm_cognitive_account.this.identity).type == "SystemAssigned" && one(azurerm_cognitive_account_project.this.identity).type == "SystemAssigned"
    error_message = "Use identities on both resources without keys."
  }
}

run "FND_STD_003_project_scope" {
  command = plan
  assert {
    condition     = azurerm_cognitive_account.this.kind == "AIServices" && azurerm_cognitive_account.this.sku_name == "S0" && azurerm_cognitive_account.this.project_management_enabled && azurerm_cognitive_account.this.custom_subdomain_name == "sample-test-001" && azurerm_cognitive_account_project.this.name == "consumer" && azurerm_cognitive_account_project.this.tags == var.tags
    error_message = "A project-enabled account and tagged project are required."
  }
}

run "FND_STD_012_no_deployment" {
  command = plan
  assert {
    condition     = length(azurerm_cognitive_deployment.this) == 0 && output.deployment_id == null
    error_message = "A missing opt-in must not plan a deployment."
  }
}

run "FND_STD_006_minimum_capacity" {
  command = plan
  variables {
    model = { "deployment_name" : "limited", "name" : "example-model", "version" : "v1", "capacity" : 1, "rai_policy_name" : "reviewed" }
  }
  assert {
    condition     = one(azurerm_cognitive_deployment.this[0].sku).capacity == 1 && one(azurerm_cognitive_deployment.this[0].sku).name == "Standard"
    error_message = "Restrict to one requested Standard unit."
  }
}

run "FND_STD_010_pin_version" {
  command = plan
  variables {
    model = { "deployment_name" : "limited", "name" : "example-model", "version" : "v1", "capacity" : 1, "rai_policy_name" : "reviewed" }
  }
  assert {
    condition     = one(azurerm_cognitive_deployment.this[0].model).format == "OpenAI" && one(azurerm_cognitive_deployment.this[0].model).version == "v1" && one(azurerm_cognitive_deployment.this[0].model).name == "example-model" && azurerm_cognitive_deployment.this[0].version_upgrade_option == "NoAutoUpgrade"
    error_message = "Require the approved model and exact version."
  }
}

run "FND_STD_011_safety" {
  command = plan
  variables {
    model = { "deployment_name" : "limited", "name" : "example-model", "version" : "v1", "capacity" : 1, "rai_policy_name" : "reviewed" }
  }
  assert {
    condition     = azurerm_cognitive_deployment.this[0].rai_policy_name == "reviewed" && azurerm_cognitive_deployment.this[0].name == "limited"
    error_message = "Use only the supplied policy and deployment."
  }
}

run "FND_STD_010_reject_zero" {
  command = plan
  variables {
    model = { "deployment_name" : "limited", "name" : "example-model", "version" : "v1", "capacity" : 0, "rai_policy_name" : "reviewed" }
  }
  expect_failures = [var.model]
}

run "FND_STD_010_reject_fraction" {
  command = plan
  variables {
    model = { "deployment_name" : "limited", "name" : "example-model", "version" : "v1", "capacity" : 1.5, "rai_policy_name" : "reviewed" }
  }
  expect_failures = [var.model]
}

run "FND_STD_010_reject_blank_version" {
  command = plan
  variables {
    model = { "deployment_name" : "limited", "name" : "example-model", "version" : "", "capacity" : 1, "rai_policy_name" : "reviewed" }
  }
  expect_failures = [var.model]
}

run "FND_STD_010_reject_blank_safety" {
  command = plan
  variables {
    model = { "deployment_name" : "limited", "name" : "example-model", "version" : "v1", "capacity" : 1, "rai_policy_name" : " " }
  }
  expect_failures = [var.model]
}

run "FND_STD_003_reject_path" {
  command = plan
  variables {
    project_name = "../escape"
  }
  expect_failures = [var.project_name]
}

run "GR_003_allocation" {
  command = plan
  assert {
    condition     = azurerm_cognitive_account.this.tags == var.tags
    error_message = "Check the four allocation values."
  }
}

run "GR_003_reject_blank" {
  command = plan
  variables {
    tags = { "owner" : "  ", "cost_centre" : "shared", "environment" : "test", "data_classification" : "synthetic" }
  }
  expect_failures = [var.tags]
}

run "GR_003_reject_missing" {
  command = plan
  variables {
    tags = {}
  }
  expect_failures = [var.tags]
}

run "GR_003_reject_duplicate_case" {
  command = plan
  variables {
    tags = { "owner" : "lab", "cost_centre" : "shared", "environment" : "test", "data_classification" : "synthetic", "OWNER" : "different" }
  }
  expect_failures = [var.tags]
}

run "FND_STD_003_reject_short_project" {
  command = plan
  variables {
    project_name = "x"
  }
  expect_failures = [var.project_name]
}
