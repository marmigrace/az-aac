mock_provider "azurerm" {
}

variables {
  cluster_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ContainerService/managedClusters/aks-example"
  upgrade_rehearsal_ref = "change-example-23"
  workload_class        = "rebuildable"
}

run "ACST_STD_002_rebuildable_workload_prerequisite" {
  command = plan
  assert {
    condition     = azurerm_kubernetes_cluster_extension.this.cluster_id == var.cluster_id && azurerm_kubernetes_cluster_extension.this.extension_type == "microsoft.azurecontainerstoragev2" && azurerm_kubernetes_cluster_extension.this.name == "acstor" && output.workload_class == "rebuildable"
    error_message = "Plan the v2 extension only on the selected cluster with a rebuildable workload declaration."
  }
}

run "refuse_cluster_id" {
  command = plan
  variables { cluster_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.cluster_id]
}

run "refuse_upgrade_rehearsal_ref" {
  command = plan
  variables { upgrade_rehearsal_ref = " " }
  expect_failures = [var.upgrade_rehearsal_ref]
}

run "refuse_workload_class" {
  command = plan
  variables { workload_class = "durable" }
  expect_failures = [var.workload_class]
}
