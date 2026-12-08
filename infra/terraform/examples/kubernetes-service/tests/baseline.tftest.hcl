mock_provider "azapi" {}
mock_provider "random" {}

variables {
  subscription_id        = "mock-subscription"
  name                   = "example-aks"
  resource_group_name    = "example"
  location               = "example-region"
  node_subnet_id         = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.Network/virtualNetworks/example/subnets/aks"
  identity_id            = "/subscriptions/mock-subscription/resourceGroups/example/providers/Microsoft.ManagedIdentity/userAssignedIdentities/example"
  admin_group_object_ids = ["00000000-0000-0000-0000-000000000000"]
  outbound_type          = "userDefinedRouting"
  system_node_pool       = { vm_size = "example-size" }
  user_node_pool         = { vm_size = "example-size" }
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "module_wiring" {
  command = plan
  assert {
    condition     = local.parent_id == "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group_name}"
    error_message = "The root must build the parent ID."
  }
}
