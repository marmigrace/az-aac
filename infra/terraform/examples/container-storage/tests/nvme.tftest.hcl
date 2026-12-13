mock_provider "azurerm" {
}

variables {
  subscription_id       = "00000000-0000-0000-0000-000000000000"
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
