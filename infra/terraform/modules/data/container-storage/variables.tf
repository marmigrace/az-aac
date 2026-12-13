variable "cluster_id" {
  type        = string
  nullable    = false
  description = "Use an existing Azure Kubernetes Service cluster ID."
  validation {
    condition     = can(regex("(?i)^/subscriptions/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/Microsoft[.]ContainerService/managedClusters/[a-z0-9_.-]+$", var.cluster_id))
    error_message = "Use an existing Azure Kubernetes Service cluster ID."
  }
}

variable "upgrade_rehearsal_ref" {
  type        = string
  nullable    = false
  description = "Give an upgrade rehearsal reference of 4 to 64 letters, digits, dots, dashes or underscores."
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9._-]{3,63}$", var.upgrade_rehearsal_ref))
    error_message = "Give an upgrade rehearsal reference of 4 to 64 letters, digits, dots, dashes or underscores."
  }
}

variable "workload_class" {
  type        = string
  nullable    = false
  description = "Use only rebuildable workloads that tolerate loss of a node."
  validation {
    condition     = var.workload_class == "rebuildable"
    error_message = "Use only rebuildable workloads that tolerate loss of a node."
  }
}
