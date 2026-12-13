mock_provider "azurerm" {}

variables {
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

run "single_incremental_resource" {
  command = plan
  assert {
    condition     = azurerm_resource_group_template_deployment.this.deployment_mode == "Incremental" && length(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources) == 1 && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].type == "Microsoft.VirtualMachineImages/imageTemplates" && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].apiVersion == "2024-02-01"
    error_message = "Plan only the selected resource with its pinned API version."
  }
}

run "VMIB_STD_015_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_resource_group_template_deployment.this.tags == var.tags && tomap(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].tags) == var.tags
    error_message = "Tag the deployment and the nested resource."
  }
}

run "VMIB_STD_004_separate_build_subnets" {
  command = plan
  assert {
    condition     = jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.vmProfile.vnetConfig.subnetId == var.build_subnet_id && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.vmProfile.vnetConfig.containerInstanceSubnetId == var.container_subnet_id
    error_message = "Use distinct approved VM and container subnets."
  }
}

run "VMIB_STD_006_pinned_inputs" {
  command = plan
  assert {
    condition     = jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.source.version == var.image_version && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.source.sku == "22_04-lts-gen2" && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.customize[0].inline[0] == "test -s /etc/os-release" && length(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.customize) == 1
    error_message = "Keep the approved Ubuntu version and inline check."
  }
}

run "manual_build_only" {
  command = plan
  assert {
    condition     = jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.autoRun.state == "Disabled" && contains(keys(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].identity.userAssignedIdentities), var.identity_id) && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.buildTimeoutInMinutes == 90
    error_message = "Bind the build identity without running the build."
  }
}

run "regional_candidate_only" {
  command = plan
  assert {
    condition     = jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.distribute[0].excludeFromLatest && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.distribute[0].galleryImageId == var.candidate_image_id && length(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.distribute) == 1 && length(jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.distribute[0].targetRegions) == 1 && jsondecode(azurerm_resource_group_template_deployment.this.template_content).resources[0].properties.distribute[0].targetRegions[0].name == var.location
    error_message = "Target the candidate gallery in this region only."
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

run "reject_invalid_identity_id" {
  command = plan
  variables {
    identity_id = "bad-identity"
  }
  expect_failures = [var.identity_id]
}

run "reject_invalid_build_subnet_id" {
  command = plan
  variables {
    build_subnet_id = "bad-subnet"
  }
  expect_failures = [var.build_subnet_id]
}

run "reject_invalid_container_subnet_id" {
  command = plan
  variables {
    container_subnet_id = "bad-subnet"
  }
  expect_failures = [var.container_subnet_id]
}

run "reject_invalid_candidate_image_id" {
  command = plan
  variables {
    candidate_image_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Compute/galleries/gallerytest/images/example-ubuntu/versions/1.2.3"
  }
  expect_failures = [var.candidate_image_id]
}

run "reject_invalid_image_version" {
  command = plan
  variables {
    image_version = "latest"
  }
  expect_failures = [var.image_version]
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

run "reject_same_subnet" {
  command = plan
  variables {
    container_subnet_id = "/SUBSCRIPTIONS/00000000-0000-0000-0000-000000000000/RESOURCEGROUPS/RG-EXAMPLE-TEST-AUE-001/PROVIDERS/MICROSOFT.NETWORK/VIRTUALNETWORKS/VNET-EXAMPLE-TEST-AUE-001/SUBNETS/SNET-EXAMPLE-TEST-AUE-001"
  }
  expect_failures = [var.container_subnet_id]
}

run "reject_different_network" {
  command = plan
  variables {
    container_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-other-test-aue-001/subnets/snet-example-test-aue-002"
  }
  expect_failures = [var.container_subnet_id]
}

run "reject_incomplete_version" {
  command = plan
  variables {
    image_version = "22.04"
  }
  expect_failures = [var.image_version]
}
