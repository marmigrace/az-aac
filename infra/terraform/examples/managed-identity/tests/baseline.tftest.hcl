# IDs are placeholders. Mock providers make no Azure call.
#
# A mock proves how the root passes values to the module and what it outputs. It
# does not prove what Azure does. The module's own tests and the policy tests
# carry the requirement proofs. No Azure test has been run for this root.
# The identity ID is shaped like an Azure ID, because the provider checks the
# shape of the ID that a federated credential or a lock takes as its parent.
mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-001"
    }
  }
}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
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

run "module_wiring" {
  command = apply
  assert {
    condition     = output.name == var.name && endswith(output.id, "/userAssignedIdentities/${var.name}")
    error_message = "The root must output the identity name and resource ID."
  }
}

run "non_default_inputs_plan" {
  command = plan
  variables {
    lock = null
    federated_credentials = [
      { name = "fic-example-001", issuer = "https://issuer.example.test", subject = "repo:example/a:environment:test" },
      { name = "fic-example-002", issuer = "https://issuer.example.test", subject = "repo:example/b:environment:test" },
    ]
  }
  assert {
    condition     = output.name == var.name
    error_message = "Non-default values must plan."
  }
}
