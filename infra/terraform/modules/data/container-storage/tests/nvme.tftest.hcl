mock_provider "azurerm" {
}

variables {
  cluster_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ContainerService/managedClusters/aks-example"
  upgrade_rehearsal_ref = "change-example-23"
  workload_class        = "rebuildable"
  nvme_pool = {
    name             = "scratch1"
    vm_size          = "Standard_L8s_v3"
    node_count       = 1
    subnet_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-storage"
    tags             = { owner = "example", environment = "test", cost_centre = "example", data_classification = "internal" }
    class_review_ref = "review-example"
    namespace        = "example-app"
    image            = "example.azurecr.io/scratch@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    size_gib         = 10
  }
}

run "ACST_STD_006_render_ephemeral_claim" {
  command = plan
  assert {
    condition = (
      yamldecode(output.cluster_manifests.storage_class).metadata.name == "local-nvme-scratch1" &&
      yamldecode(yamldecode(output.cluster_manifests.storage_class).metadata.annotations["storageoperator.acstor.io/nodeAffinity"]).requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].key == "kubernetes.azure.com/agentpool" &&
      yamldecode(yamldecode(output.cluster_manifests.storage_class).metadata.annotations["storageoperator.acstor.io/nodeAffinity"]).requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].operator == "In" &&
      one(yamldecode(yamldecode(output.cluster_manifests.storage_class).metadata.annotations["storageoperator.acstor.io/nodeAffinity"]).requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].values) == "scratch1" &&
      yamldecode(output.cluster_manifests.storage_class).provisioner == "localdisk.csi.acstor.io" &&
      yamldecode(output.cluster_manifests.storage_class).reclaimPolicy == "Delete" &&
      yamldecode(output.cluster_manifests.storage_class).volumeBindingMode == "WaitForFirstConsumer" &&
      yamldecode(output.cluster_manifests.workload).spec.volumes[0].ephemeral.volumeClaimTemplate.spec.storageClassName == yamldecode(output.cluster_manifests.storage_class).metadata.name &&
      yamldecode(output.cluster_manifests.workload).spec.volumes[0].ephemeral.volumeClaimTemplate.spec.resources.requests.storage == "10Gi" &&
      yamldecode(output.cluster_manifests.workload).spec.nodeSelector["kubernetes.azure.com/agentpool"] == "scratch1" &&
      !yamldecode(output.cluster_manifests.workload).spec.automountServiceAccountToken
    )
    error_message = "The disposable pod must request the reviewed local class and run on the selected pool."
  }
}

run "installer_only" {
  command = plan
  variables { nvme_pool = null }
  assert {
    condition     = output.nvme_pool_id == null && length(output.cluster_manifests) == 0
    error_message = "Omitting the pool must leave only the installer."
  }
}

run "ACST_STD_015_private_tagged_pool" {
  command = plan
  assert {
    condition = (
      azurerm_kubernetes_cluster_node_pool.nvme[0].tags["owner"] == "example" &&
      azurerm_kubernetes_cluster_node_pool.nvme[0].kubernetes_cluster_id == var.cluster_id &&
      azurerm_kubernetes_cluster_node_pool.nvme[0].os_disk_type == "Managed" &&
      azurerm_kubernetes_cluster_node_pool.nvme[0].host_encryption_enabled &&
      !azurerm_kubernetes_cluster_node_pool.nvme[0].node_public_ip_enabled
    )
    error_message = "Use a tagged pool with host encryption, a managed OS disk and no public IP."
  }
}

run "refuse_mutable_image" {
  command = plan
  variables { nvme_pool = merge(var.nvme_pool, { image = "example.azurecr.io/app:latest" }) }
  expect_failures = [var.nvme_pool]
}

run "refuse_missing_review" {
  command = plan
  variables { nvme_pool = merge(var.nvme_pool, { class_review_ref = "" }) }
  expect_failures = [var.nvme_pool]
}

run "refuse_empty_pool" {
  command = plan
  variables { nvme_pool = merge(var.nvme_pool, { node_count = 0 }) }
  expect_failures = [var.nvme_pool]
}

run "refuse_missing_tags" {
  command = plan
  variables { nvme_pool = merge(var.nvme_pool, { tags = {} }) }
  expect_failures = [var.nvme_pool]
}

run "refuse_invalid_size" {
  command = plan
  variables { nvme_pool = merge(var.nvme_pool, { size_gib = 0 }) }
  expect_failures = [var.nvme_pool]
}

run "refuse_system_namespace" {
  command = plan
  variables { nvme_pool = merge(var.nvme_pool, { namespace = "kube-system" }) }
  expect_failures = [var.nvme_pool]
}

run "refuse_foreign_subnet" {
  command = plan
  variables { nvme_pool = merge(var.nvme_pool, { subnet_id = replace(var.nvme_pool.subnet_id, "000000000000", "000000000001") }) }
  expect_failures = [var.nvme_pool]
}

run "refuse_competing_tag_names" {
  command = plan
  variables { nvme_pool = merge(var.nvme_pool, { tags = merge(var.nvme_pool.tags, { Owner = "other" }) }) }
  expect_failures = [var.nvme_pool]
}
