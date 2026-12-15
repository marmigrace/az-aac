# IDs are placeholders. Mock providers make no Azure calls.
#
# What a mock proves. A plan run reads the values the module sends to the
# provider, because the module sets them and the mock cannot change them. An
# apply run on a mock returns made-up values for anything Azure would compute,
# so it proves only how the module wires outputs. No run here proves what Azure
# does. The kit in infra/tests/azure/managed-identity does that, and it has not
# been run.
#
# Runs named MI_STD_nnn cover that line of
# architecture/standards/managed-identity.yaml. A line the module does not set is
# listed in the module README.
# The identity ID is shaped like an Azure ID, because the provider checks the
# shape of the ID that a federated credential takes as its parent.
mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-001"
    }
  }
}

variables {
  name                = "id-example-test-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "MI_STD_014_lock_is_can_not_delete_by_default" {
  command = plan
  assert {
    condition     = length(azurerm_management_lock.this) == 1 && azurerm_management_lock.this[0].lock_level == "CanNotDelete"
    error_message = "MI-STD-014: the identity needs a CanNotDelete lock unless the caller turns it off."
  }
}

# The identity ID is unknown at plan, so this run applies on the mock.
run "MI_STD_014_lock_scope_is_the_identity" {
  command = apply
  assert {
    condition     = azurerm_management_lock.this[0].scope == azurerm_user_assigned_identity.this.id
    error_message = "MI-STD-014: the lock must sit on the identity, not on its resource group."
  }
}

run "MI_STD_014_lock_note_claims_only_the_identity" {
  command = plan
  assert {
    condition     = azurerm_management_lock.this[0].notes == "Cannot delete the identity."
    error_message = "MI-STD-014: the lock note must not claim to protect child resources. One Azure CLI run in East US refused deleting a federated credential under the lock and allowed creating one; the Terraform path was not tested."
  }
}

run "MI_STD_019_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "MI_STD_019_blank_tag_rejected" {
  command = plan
  variables {
    tags = {
      cost_centre         = "shared"
      owner               = " "
      environment         = "test"
      data_classification = "internal"
    }
  }
  expect_failures = [var.tags]
}

run "MI_STD_017_name_too_short_rejected" {
  command = plan
  variables { name = "id" }
  expect_failures = [var.name]
}

run "MI_STD_017_name_of_129_characters_rejected" {
  command = plan
  variables { name = join("", [for i in range(129) : "a"]) }
  expect_failures = [var.name]
}

run "MI_STD_017_name_of_128_characters_accepted" {
  command = plan
  variables { name = join("", [for i in range(128) : "a"]) }
  assert {
    condition     = azurerm_user_assigned_identity.this.name == var.name
    error_message = "MI-STD-017: a 128-character name is allowed. The 24-character host limit is in the variable description."
  }
}

run "MI_STD_017_name_with_underscore_and_hyphen_accepted" {
  command = plan
  variables { name = "id_example-test_001" }
  assert {
    condition     = azurerm_user_assigned_identity.this.name == "id_example-test_001"
    error_message = "MI-STD-017: underscores and hyphens are allowed inside a name."
  }
}

run "MI_STD_017_name_with_a_space_rejected" {
  command = plan
  variables { name = "id example" }
  expect_failures = [var.name]
}

run "MI_STD_017_name_starting_with_a_hyphen_rejected" {
  command = plan
  variables { name = "-id-example" }
  expect_failures = [var.name]
}

run "MI_STD_014_read_only_lock_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

run "throwaway_test_settings_plan_without_a_lock" {
  command = plan
  variables { lock = null }
  assert {
    condition     = length(azurerm_management_lock.this) == 0
    error_message = "lock = null is for a throwaway test identity and must create no lock."
  }
}

run "MI_STD_005_credential_keeps_issuer_and_subject_with_the_fixed_audience" {
  command = plan
  variables {
    federated_credentials = [{
      name    = "fic-example-001"
      issuer  = "https://issuer.example.test"
      subject = "repo:example/example:environment:test"
    }]
  }
  assert {
    condition = alltrue([length(azurerm_federated_identity_credential.slot_01) == 1,
      azurerm_federated_identity_credential.slot_01[0].name == "fic-example-001",
      azurerm_federated_identity_credential.slot_01[0].issuer == "https://issuer.example.test",
      azurerm_federated_identity_credential.slot_01[0].subject == "repo:example/example:environment:test",
      one(azurerm_federated_identity_credential.slot_01[0].audience) == "api://AzureADTokenExchange",
    ])
    error_message = "MI-STD-005: the credential must keep its name, issuer and subject, and the audience must be api://AzureADTokenExchange."
  }
}

run "MI_STD_005_twenty_credentials_create_one_resource_each" {
  command = plan
  variables {
    federated_credentials = [for i in range(20) : {
      name    = format("fic-example-%03d", i)
      issuer  = "https://issuer.example.test"
      subject = format("repo:example/example:environment:test%02d", i)
    }]
  }
  assert {
    condition = alltrue([length(azurerm_federated_identity_credential.slot_01) == 1,
      length(azurerm_federated_identity_credential.slot_20) == 1,
      azurerm_federated_identity_credential.slot_20[0].name == "fic-example-019",
    ])
    error_message = "MI-STD-005: an identity holds at most 20 credentials, and all 20 must plan."
  }
}

run "MI_STD_005_twenty_one_credentials_rejected" {
  command = plan
  variables {
    federated_credentials = [for i in range(21) : {
      name    = format("fic-example-%03d", i)
      issuer  = "https://issuer.example.test"
      subject = format("repo:example/example:environment:test%02d", i)
    }]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_006_wildcard_subject_rejected" {
  command = plan
  variables {
    federated_credentials = [{
      name    = "fic-example-001"
      issuer  = "https://issuer.example.test"
      subject = "repo:example/*:environment:test"
    }]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_005_credential_name_of_two_characters_rejected" {
  command = plan
  variables {
    federated_credentials = [{
      name    = "fi"
      issuer  = "https://issuer.example.test"
      subject = "repo:example/example:environment:test"
    }]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_005_credential_name_of_121_characters_rejected" {
  command = plan
  variables {
    federated_credentials = [{
      name    = join("", [for i in range(121) : "a"])
      issuer  = "https://issuer.example.test"
      subject = "repo:example/example:environment:test"
    }]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_005_duplicate_credential_name_rejected" {
  command = plan
  variables {
    federated_credentials = [
      { name = "fic-example-001", issuer = "https://issuer.example.test", subject = "repo:example/a:environment:test" },
      { name = "fic-example-001", issuer = "https://issuer.example.test", subject = "repo:example/b:environment:test" },
    ]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_005_duplicate_issuer_and_subject_rejected" {
  command = plan
  variables {
    federated_credentials = [
      { name = "fic-example-001", issuer = "https://issuer.example.test", subject = "repo:example/a:environment:test" },
      { name = "fic-example-002", issuer = "https://issuer.example.test", subject = "repo:example/a:environment:test" },
    ]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_005_blank_issuer_rejected" {
  command = plan
  variables {
    federated_credentials = [{ name = "fic-example-001", issuer = " ", subject = "repo:example/a:environment:test" }]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_005_subject_of_601_characters_rejected" {
  command = plan
  variables {
    federated_credentials = [{ name = "fic-example-001", issuer = "https://issuer.example.test", subject = join("", [for i in range(601) : "a"]) }]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_005_issuer_of_601_characters_rejected" {
  command = plan
  variables {
    federated_credentials = [{ name = "fic-example-001", issuer = join("", [for i in range(601) : "a"]), subject = "repo:example/a:environment:test" }]
  }
  expect_failures = [var.federated_credentials]
}

run "MI_STD_006_blank_subject_rejected" {
  command = plan
  variables {
    federated_credentials = [{ name = "fic-example-001", issuer = "https://issuer.example.test", subject = "" }]
  }
  expect_failures = [var.federated_credentials]
}

# An apply on a mock returns made-up IDs. This proves the outputs read the
# identity, not what Azure returns.
run "outputs_read_the_identity" {
  command = apply
  assert {
    condition = (
      output.id == azurerm_user_assigned_identity.this.id &&
      output.principal_id == azurerm_user_assigned_identity.this.principal_id &&
      output.client_id == azurerm_user_assigned_identity.this.client_id &&
      output.tenant_id == azurerm_user_assigned_identity.this.tenant_id &&
      output.name == var.name
    )
    error_message = "The module must output the identity's id, principal_id, client_id, tenant_id and name."
  }
}

run "MI_STD_005_two_credentials_apply_under_the_identity" {
  command = apply
  variables {
    federated_credentials = [
      { name = "fic-example-001", issuer = "https://issuer.example.test", subject = "repo:example/a:environment:test" },
      { name = "fic-example-002", issuer = "https://issuer.example.test", subject = "repo:example/b:environment:test" },
    ]
  }
  assert {
    condition = alltrue([azurerm_federated_identity_credential.slot_01[0].parent_id == azurerm_user_assigned_identity.this.id,
      azurerm_federated_identity_credential.slot_02[0].parent_id == azurerm_user_assigned_identity.this.id,
      length(azurerm_federated_identity_credential.slot_03) == 0,
    ])
    error_message = "MI-STD-005: each credential belongs to the identity, and no extra credential is made."
  }
}

run "MI_STD_006_exact_subject_reaches_the_credential" {
  command = plan
  variables {
    federated_credentials = [{
      name    = "fic-example-001"
      issuer  = "https://issuer.example.test"
      subject = "repo:example/one-workload:environment:test"
    }]
  }
  assert {
    condition     = azurerm_federated_identity_credential.slot_01[0].subject == "repo:example/one-workload:environment:test"
    error_message = "MI-STD-006: the credential must carry the exact subject it was given, unchanged."
  }
}

run "MI_STD_019_tags_reach_the_identity" {
  command = plan
  assert {
    condition     = azurerm_user_assigned_identity.this.tags == var.tags
    error_message = "MI-STD-019: the identity must carry the four required tags with the values given."
  }
}
