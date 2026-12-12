# Synthetic values for plan-only mocks. The version, key bytes and IDs are not live inputs.
mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "vmss-example-test-aue-001"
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
  size           = "Standard_D2s_v5"
  admin_username = "exampleops"
  ssh_public_key = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPwwF59TKBelmlw05ey1iIxqwitwGN+AmRYRYACcfoo0"
  image_version  = "22.04.202501010"
  zones          = ["1", "2"]
  capacity       = { minimum = 2, desired = 3, maximum = 5 }
}

run "VMSS_STD_009_root_outputs" {
  command = plan
  assert {
    condition     = output.instances == 3 && output.image_urn == "Canonical:0001-com-ubuntu-server-jammy:22_04-lts-gen2:22.04.202501010"
    error_message = "Forward instance capacity and image version."
  }
}

run "VMSS_STD_005_reject_invalid_subscription" {
  command = plan
  variables {
    subscription_id = "example"
  }
  expect_failures = [var.subscription_id]
}
