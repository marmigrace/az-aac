variable "subscription_id" {
  type     = string
  nullable = false
}

variable "name" {
  type     = string
  nullable = false
}

variable "resource_group_name" {
  type     = string
  nullable = false
}

variable "location" {
  type     = string
  nullable = false
}

variable "node_subnet_id" {
  type     = string
  nullable = false
}

variable "identity_id" {
  type     = string
  nullable = false
}

variable "outbound_type" {
  type     = string
  nullable = false
}

variable "admin_group_object_ids" {
  type     = list(string)
  nullable = false
}

variable "tags" {
  type     = map(string)
  nullable = false
}

variable "system_node_pool" {
  type = object({
    vm_size   = string
    min_count = optional(number, 3)
    max_count = optional(number, 5)
  })
  nullable = false
}

variable "user_node_pool" {
  type = object({
    vm_size   = string
    min_count = optional(number, 2)
    max_count = optional(number, 5)
  })
  nullable = false
}

# Optional. Defaults match the module, which also validates the values.

variable "availability_zones" {
  description = "Use an empty list only in a region without zones."
  type        = list(string)
  default     = ["1", "2", "3"]
  nullable    = false
}

variable "sku_tier" {
  type     = string
  default  = "Standard"
  nullable = false
}

variable "defender_workspace_id" {
  description = "Log Analytics workspace for Defender for Containers, or null. Has a charge."
  type        = string
  default     = null
}

variable "diagnostic_settings" {
  type = map(object({
    name = optional(string)
    log_categories = optional(set(string), [
      "cloud-controller-manager",
      "cluster-autoscaler",
      "csi-azuredisk-controller",
      "csi-azurefile-controller",
      "csi-snapshot-controller",
      "guard",
      "kube-apiserver",
      "kube-audit-admin",
      "kube-controller-manager",
      "kube-scheduler",
    ])
    log_groups                  = optional(set(string), [])
    metric_categories           = optional(set(string), ["AllMetrics"])
    workspace_resource_id       = optional(string)
    storage_account_resource_id = optional(string)
  }))
  default  = {}
  nullable = false
}

variable "lock" {
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = null
}

variable "enable_telemetry" {
  type     = bool
  default  = false
  nullable = false
}
