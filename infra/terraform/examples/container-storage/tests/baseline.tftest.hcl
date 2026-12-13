mock_provider "azurerm" {
}

variables {
  subscription_id       = "00000000-0000-0000-0000-000000000000"
  cluster_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ContainerService/managedClusters/aks-example"
  upgrade_rehearsal_ref = "change-example-23"
  workload_class        = "rebuildable"
}

run "inspect_service_contract" {
  command = plan
  assert {
    condition     = output.extension_type == "microsoft.azurecontainerstoragev2" && output.cluster_id == var.cluster_id
    error_message = "The example must return the selected service profile."
  }
}

run "refuse_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}

run "refuse_cross_subscription_attachment" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}
