mock_provider "azurerm" {}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000000"
  name                = "image-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-aue-001"
  build_subnet_id     = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
  container_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-002"
  candidate_image_id  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Compute/galleries/gallerytest/images/example-ubuntu"
  image_version       = "22.04.202501010"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "example_contract" {
  command = plan
  assert {
    condition     = output.template_name == "image-example-test-aue-001" && output.image_version == "22.04.202501010"
    error_message = "Forward the service outputs from the selected profile."
  }
}

run "reject_invalid_subscription" {
  command = plan
  variables {
    subscription_id = "bad-id"
  }
  expect_failures = [var.subscription_id]
}

run "reject_cross_subscription" {
  command = plan
  variables {
    subscription_id = "00000000-0000-0000-0000-000000000009"
  }
  expect_failures = [var.subscription_id]
}
