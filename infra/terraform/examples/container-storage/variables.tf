variable "cluster_id" {
  type        = string
  nullable    = false
  description = "Use an existing Azure Kubernetes Service cluster ID."
}

variable "upgrade_rehearsal_ref" {
  type        = string
  nullable    = false
  description = "Give an upgrade rehearsal reference of 4 to 64 letters, digits, dots, dashes or underscores."
}

variable "workload_class" {
  type        = string
  nullable    = false
  description = "Use only rebuildable workloads that tolerate loss of a node."
}

variable "subscription_id" {
  type        = string
  nullable    = false
  description = "Use the approved deployment subscription ID."
  validation {
    condition     = can(regex("(?i)^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$", var.subscription_id))
    error_message = "Supply a subscription GUID."
  }
  validation {
    condition     = startswith(lower(var.cluster_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use cluster_id in the deployment subscription."
  }
}
