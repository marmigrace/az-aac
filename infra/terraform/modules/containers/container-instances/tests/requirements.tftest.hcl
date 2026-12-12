# Synthetic values for plan-only mocks. The version, key bytes and IDs are not live inputs.
mock_provider "azurerm" {}

variables {
  name                = "aci-example-test-aue-001"
  location            = "australiaeast"
  resource_group_name = "rg-example-test-aue-001"
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
  identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-aue-001"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
  registry_server           = "crexampletestaue001.azurecr.io"
  repository                = "example/job"
  image_digest              = "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  bypass_approval_reference = "mock-network-review"
  support_reference         = "mock-support-review"
}

run "ACI_STD_001_external_state" {
  command = plan
  assert {
    condition     = length(azurerm_container_group.this.container[0].volume) == 0 && length(azurerm_container_group.this.init_container) == 0
    error_message = "Use external state. Do not mount a key-backed volume."
  }
}

run "ACI_STD_002_one_subnet" {
  command = plan
  assert {
    condition     = one(azurerm_container_group.this.subnet_ids) == var.subnet_id
    error_message = "Use only the supplied subnet. Check delegation externally."
  }
}

run "ACI_STD_002_reject_non_subnet" {
  command = plan
  variables {
    subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
  }
  expect_failures = [var.subnet_id]
}

run "ACI_STD_004_private_only" {
  command = plan
  assert {
    condition     = azurerm_container_group.this.ip_address_type == "Private" && one(azurerm_container_group.this.container[0].ports).port == 443 && one(azurerm_container_group.this.container[0].ports).protocol == "TCP" && one(azurerm_container_group.this.exposed_port).port == 443 && one(azurerm_container_group.this.exposed_port).protocol == "TCP"
    error_message = "Declare only private TCP 443. The job must have no listener."
  }
}

run "ACI_STD_005_job_identity" {
  command = plan
  assert {
    condition     = azurerm_container_group.this.identity[0].type == "UserAssigned" && one(azurerm_container_group.this.identity[0].identity_ids) == var.identity_id
    error_message = "Attach only the approved job identity."
  }
}

run "ACI_STD_006_registry_identity" {
  command = plan
  assert {
    condition     = one(azurerm_container_group.this.image_registry_credential).user_assigned_identity_id == var.identity_id && one(azurerm_container_group.this.image_registry_credential).server == var.registry_server && one(azurerm_container_group.this.image_registry_credential).username == null && one(azurerm_container_group.this.image_registry_credential).password == null
    error_message = "Use the attached identity to pull from the approved registry without passwords."
  }
}

run "ACI_STD_006_reject_no_review" {
  command = plan
  variables {
    bypass_approval_reference = " "
  }
  expect_failures = [azurerm_container_group.this]
}

run "ACI_STD_006_reject_no_support" {
  command = plan
  variables {
    support_reference = ""
  }
  expect_failures = [azurerm_container_group.this]
}

run "ACI_STD_006_reject_untrusted_domain" {
  command = plan
  variables {
    registry_server = "registry.azurecr.io.example.org"
  }
  expect_failures = [var.registry_server]
}

run "ACI_STD_008_one_off" {
  command = plan
  assert {
    condition     = azurerm_container_group.this.restart_policy == "Never"
    error_message = "Stop after success. A failed execution may still repeat."
  }
}

run "ACI_STD_013_linux_group" {
  command = plan
  assert {
    condition     = azurerm_container_group.this.os_type == "Linux" && length(azurerm_container_group.this.container) == 1
    error_message = "Use one Linux container."
  }
}

run "ACI_STD_014_release_digest" {
  command = plan
  assert {
    condition     = azurerm_container_group.this.container[0].image == "crexampletestaue001.azurecr.io/example/job@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" && output.image == azurerm_container_group.this.container[0].image
    error_message = "Use the approved registry, repository and digest."
  }
}

run "ACI_STD_014_reject_tag" {
  command = plan
  variables {
    repository = "job:latest"
  }
  expect_failures = [var.repository]
}

run "ACI_STD_014_reject_short_digest" {
  command = plan
  variables {
    image_digest = "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
  expect_failures = [var.image_digest]
}

run "ACI_STD_014_reject_trailing_text" {
  command = plan
  variables {
    image_digest = "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaf"
  }
  expect_failures = [var.image_digest]
}

run "ACI_STD_015_task_capacity" {
  command = plan
  assert {
    condition     = azurerm_container_group.this.container[0].cpu == 1 && azurerm_container_group.this.container[0].memory == 1.5
    error_message = "Request one core and 1.5 GB. Measure peak and completion time separately."
  }
}

run "ACI_STD_016_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_container_group.this.tags == var.tags
    error_message = "Copy all required cost tags at creation."
  }
}

run "ACI_STD_016_reject_blank_cost_centre" {
  command = plan
  variables {
    tags = { cost_centre = "  ", owner = "team", environment = "test", data_classification = "public" }
  }
  expect_failures = [var.tags]
}

run "ACI_STD_016_reject_missing_tags" {
  command = plan
  variables {
    tags = {}
  }
  expect_failures = [var.tags]
}
