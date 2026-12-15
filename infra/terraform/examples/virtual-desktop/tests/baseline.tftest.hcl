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
  subscription_id = "00000000-0000-0000-0000-000000000000"
  name            = "hp-example-test-001"
  location        = "example-region"
  host_subnet_id  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001/subnets/snet-desktop"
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

run "AVD_STD_006_root_handover" {
  command = plan

  assert {
    condition     = output.host_handover.sessions_after_one_loss == 8 && output.host_handover.host_pool_name == var.name && output.host_handover.host_subnet_id == var.host_subnet_id && output.host_handover.session_host_ids == var.session_host_ids
    error_message = "The example lost a required module output."
  }
}

run "invalid_subscription" {
  command = plan
  variables { subscription_id = "placeholder" }
  expect_failures = [var.subscription_id]
}
