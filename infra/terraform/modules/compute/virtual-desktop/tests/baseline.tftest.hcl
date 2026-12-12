# Only plan against the AzureRM mock. All identifiers and endpoints are synthetic.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_virtual_desktop_host_pool" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.DesktopVirtualization/hostPools/hp-example-test-001" }
  }
  mock_resource "azurerm_virtual_desktop_workspace" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.DesktopVirtualization/workspaces/hp-example-test-001-ws" }
  }
  mock_resource "azurerm_virtual_desktop_application_group" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.DesktopVirtualization/applicationGroups/hp-example-test-001-desktop" }
  }
}

variables {
  name           = "hp-example-test-001"
  location       = "example-region"
  host_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/snet-desktop"
  session_host_ids = [
    "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Compute/virtualMachines/vm-example-test-001",
    "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Compute/virtualMachines/vm-example-test-002"
  ]
  max_sessions        = 8
  required_sessions   = 8
  resource_group_name = "rg-example-test-example-region-001"
  tags = {
    owner               = "platform"
    environment         = "test"
    cost_centre         = "shared"
    data_classification = "internal"
  }
}

run "GR_003_required_tags" {
  command = plan

  assert {
    condition     = azurerm_virtual_desktop_host_pool.this.tags == var.tags && azurerm_virtual_desktop_application_group.this.tags == var.tags && azurerm_virtual_desktop_workspace.this.tags == var.tags
    error_message = "Each taggable resource must receive every supplied tag."
  }
}

run "GR_003_missing_tag" {
  command = plan
  variables { tags = { owner = "platform" } }
  expect_failures = [var.tags]
}

run "GR_003_blank_tag" {
  command = plan
  variables { tags = { owner = "  ", environment = "test", data_classification = "internal", cost_centre = "shared" } }
  expect_failures = [var.tags]
}

run "GR_003_case_collision" {
  command = plan
  variables { tags = { owner = "platform", OWNER = "another", environment = "test", data_classification = "internal", cost_centre = "shared" } }
  expect_failures = [var.tags]
}

run "AVD_STD_006_one_host_down" {
  command = plan

  assert {
    condition     = azurerm_virtual_desktop_host_pool.this.type == "Pooled" && azurerm_virtual_desktop_host_pool.this.load_balancer_type == "BreadthFirst" && azurerm_virtual_desktop_host_pool.this.maximum_sessions_allowed == 8 && output.host_handover.sessions_after_one_loss == 8
    error_message = "One of two identical hosts must still cover the eight-session demand."
  }
}

run "AVD_STD_006_one_session" {
  command = plan
  variables {
    max_sessions      = 1
    required_sessions = 1
  }
  assert {
    condition     = azurerm_virtual_desktop_host_pool.this.maximum_sessions_allowed == 1 && output.host_handover.sessions_after_one_loss == 1
    error_message = "Allow the minimum supported candidate limit."
  }
}

run "GR_001_private_feed_and_connection" {
  command = plan

  assert {
    condition     = azurerm_virtual_desktop_host_pool.this.public_network_access == "Disabled" && !azurerm_virtual_desktop_workspace.this.public_network_access_enabled
    error_message = "Require private connectivity for the service workspace and host pool."
  }
}

run "desktop_association" {
  command = plan

  assert {
    condition     = azurerm_virtual_desktop_application_group.this.type == "Desktop" && azurerm_virtual_desktop_host_pool.this.preferred_app_group_type == "Desktop" && azurerm_virtual_desktop_application_group.this.host_pool_id == output.host_pool_id && azurerm_virtual_desktop_workspace_application_group_association.this.workspace_id == output.workspace_id && azurerm_virtual_desktop_workspace_application_group_association.this.application_group_id == output.application_group_id && azurerm_virtual_desktop_application_group.this.default_desktop_display_name == var.name
    error_message = "Publish only the desktop application group from this pool to this workspace."
  }
}

run "AVD_STD_012_explicit_start_control" {
  command = plan

  assert {
    condition     = !azurerm_virtual_desktop_host_pool.this.start_vm_on_connect
    error_message = "The scaling owner must manage host availability."
  }
}

run "AVD_STD_006_one_over_capacity" {
  command = plan
  variables { required_sessions = 9 }
  expect_failures = [var.required_sessions]
}

run "AVD_STD_006_fractional_limit" {
  command = plan
  variables { max_sessions = 8.5 }
  expect_failures = [var.max_sessions]
}

run "AVD_STD_006_invalid_upper_bound" {
  command = plan
  variables { max_sessions = 1000000 }
  expect_failures = [var.max_sessions]
}

run "AVD_STD_006_duplicate_host" {
  command = plan
  variables { session_host_ids = ["/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Compute/virtualMachines/vm-example-test-001", "/SUBSCRIPTIONS/00000000-0000-0000-0000-000000000000/RESOURCEGROUPS/RG-EXAMPLE-TEST-EXAMPLE-REGION-001/PROVIDERS/MICROSOFT.COMPUTE/VIRTUALMACHINES/VM-EXAMPLE-TEST-001"] }
  expect_failures = [var.session_host_ids]
}

run "AVD_STD_001_reserved_subnet" {
  command = plan
  variables { host_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/GatewaySubnet" }
  expect_failures = [var.host_subnet_id]
}
