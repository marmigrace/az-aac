variable "nvme_pool" {
  description = "Optional dedicated Linux user pool and disposable workload. Check free NVMe capacity per node and confirm the cluster owner reviewed the pool-specific storage class."
  type = object({
    name             = string
    vm_size          = string
    node_count       = number
    subnet_id        = string
    tags             = map(string)
    class_review_ref = string
    namespace        = string
    image            = string
    size_gib         = number
  })
  default = null

  validation {
    condition = var.nvme_pool == null ? true : try(
      can(regex("^[a-z][a-z0-9]{0,11}$", var.nvme_pool.name)) &&
      can(regex("^Standard_[A-Za-z0-9_]+$", var.nvme_pool.vm_size)) &&
      var.nvme_pool.node_count == floor(var.nvme_pool.node_count) &&
      var.nvme_pool.node_count >= 1 && var.nvme_pool.node_count <= 1000 &&
      can(regex("(?i)^/subscriptions/[a-f0-9-]+/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/virtualNetworks/[^/ ]+/subnets/[^/ ]+$", var.nvme_pool.subnet_id)) &&
      lower(split("/", var.nvme_pool.subnet_id)[2]) == lower(split("/", var.cluster_id)[2]) &&
      length(distinct([for key in keys(var.nvme_pool.tags) : lower(key)])) == length(var.nvme_pool.tags) &&
      alltrue([for k in ["cost_centre", "owner", "environment", "data_classification"] : length(trimspace(var.nvme_pool.tags[k])) > 0]),
    false)
    error_message = "Supply a Linux pool name, VM size, whole node count from 1 to 1000, a subnet in the cluster subscription and all four GR-003 tags."
  }

  validation {
    condition = var.nvme_pool == null ? true : try(
      can(regex("^[A-Za-z0-9][A-Za-z0-9._-]{3,63}$", var.nvme_pool.class_review_ref)) &&
      can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.nvme_pool.namespace)) &&
      !startswith(var.nvme_pool.namespace, "kube-") && var.nvme_pool.namespace != "default" &&
      can(regex("^[a-z0-9]+[.]azurecr[.]io/[a-z0-9]+([._/-][a-z0-9]+)*@sha256:[a-f0-9]{64}$", var.nvme_pool.image)) &&
      var.nvme_pool.size_gib == floor(var.nvme_pool.size_gib) && var.nvme_pool.size_gib > 0,
    false)
    error_message = "Use a review reference, a dedicated workload namespace, an Azure Container Registry image pinned by SHA-256 digest and a positive whole number of GiB."
  }
}

# ACST-STD-002, ACST-STD-008, ACST-STD-015. The operator must confirm
# host encryption support and free local devices for the selected VM size.
resource "azurerm_kubernetes_cluster_node_pool" "nvme" {
  count = var.nvme_pool == null ? 0 : 1

  name                    = var.nvme_pool.name
  kubernetes_cluster_id   = var.cluster_id
  mode                    = "User"
  os_type                 = "Linux"
  os_disk_type            = "Managed"
  kubelet_disk_type       = "OS"
  node_public_ip_enabled  = false
  host_encryption_enabled = true
  vm_size                 = var.nvme_pool.vm_size
  node_count              = var.nvme_pool.node_count
  vnet_subnet_id          = var.nvme_pool.subnet_id
  tags                    = var.nvme_pool.tags
}

# ACST-STD-006. Azure Container Storage v2 presents local NVMe through
# a StorageClass. The cluster owner reconciles these objects separately.
locals {
  storage_class = var.nvme_pool == null ? null : {
    apiVersion = "storage.k8s.io/v1"
    kind       = "StorageClass"
    metadata = {
      name = "local-nvme-${var.nvme_pool.name}"
      annotations = {
        "storageoperator.acstor.io/nodeAffinity" = yamlencode({
          requiredDuringSchedulingIgnoredDuringExecution = {
            nodeSelectorTerms = [{
              matchExpressions = [{
                key      = "kubernetes.azure.com/agentpool"
                operator = "In"
                values   = [var.nvme_pool.name]
              }]
            }]
          }
        })
      }
    }
    provisioner          = "localdisk.csi.acstor.io"
    reclaimPolicy        = "Delete"
    volumeBindingMode    = "WaitForFirstConsumer"
    allowVolumeExpansion = true
  }
  disposable_pod = var.nvme_pool == null ? null : {
    apiVersion = "v1"
    kind       = "Pod"
    metadata = {
      name      = "nvme-${var.nvme_pool.name}"
      namespace = var.nvme_pool.namespace
    }
    spec = {
      automountServiceAccountToken = false
      restartPolicy                = "Never"
      nodeSelector                 = { "kubernetes.azure.com/agentpool" = azurerm_kubernetes_cluster_node_pool.nvme[0].name }
      securityContext = {
        runAsNonRoot   = true
        runAsUser      = 10000
        fsGroup        = 10000
        seccompProfile = { type = "RuntimeDefault" }
      }
      containers = [{
        name  = "scratch"
        image = var.nvme_pool.image
        securityContext = {
          allowPrivilegeEscalation = false
          readOnlyRootFilesystem   = true
          capabilities             = { drop = ["ALL"] }
        }
        resources = {
          requests = { cpu = "100m", memory = "128Mi" }
          limits   = { cpu = "500m", memory = "256Mi" }
        }
        volumeMounts = [{ name = "scratch", mountPath = "/scratch" }]
      }]
      volumes = [{
        name = "scratch"
        ephemeral = {
          volumeClaimTemplate = {
            spec = {
              volumeMode       = "Filesystem"
              accessModes      = ["ReadWriteOnce"]
              storageClassName = local.storage_class.metadata.name
              resources        = { requests = { storage = "${var.nvme_pool.size_gib}Gi" } }
            }
          }
        }
      }]
    }
  }
}

output "nvme_pool_id" {
  description = "Managed node pool ID when enabled."
  value       = one(azurerm_kubernetes_cluster_node_pool.nvme[*].id)
}

output "cluster_manifests" {
  description = "Separate Kubernetes phase. Review the class before submitting the disposable pod."
  value = var.nvme_pool == null ? {} : {
    storage_class = yamlencode(local.storage_class)
    workload      = yamlencode(local.disposable_pod)
  }
}
