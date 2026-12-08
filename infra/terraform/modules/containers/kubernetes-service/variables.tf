variable "name" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9_-]{0,61}[A-Za-z0-9]$", var.name))
    error_message = "Cluster name must be 2-63 letters, numbers, underscores or hyphens."
  }
}

variable "parent_id" {
  description = "Resource ID of an existing resource group."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^/subscriptions/[^/]+/resourceGroups/[^/]*[^/ .]$", var.parent_id))
    error_message = "Provide the resource ID of an existing resource group."
  }
}

variable "location" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && var.location == trimspace(var.location)
    error_message = "Provide a region without surrounding whitespace."
  }
}

variable "tags" {
  type     = map(string)
  nullable = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 requires nonblank cost_centre, owner, environment and data_classification tags."
  }
}

variable "node_subnet_id" {
  description = "Resource ID of an existing subnet for the nodes."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("/virtualNetworks/[^/]+/subnets/[^/ ]+$", var.node_subnet_id))
    error_message = "Provide the resource ID of a subnet."
  }
}

variable "identity_id" {
  description = "User-assigned managed identity for the cluster. It needs network rights on the subnet and route table."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("/userAssignedIdentities/[^/ ]+$", var.identity_id))
    error_message = "Provide the resource ID of a user-assigned managed identity."
  }
}

variable "admin_group_object_ids" {
  description = "Microsoft Entra groups that administer the cluster. Local accounts are off."
  type        = list(string)
  nullable    = false
  validation {
    condition     = length(var.admin_group_object_ids) > 0 && alltrue([for id in var.admin_group_object_ids : length(trimspace(id)) > 0])
    error_message = "Provide at least one administrator group object ID."
  }
}

variable "outbound_type" {
  description = "Outbound path. Prepare it before the cluster is created. Changing it later causes downtime."
  type        = string
  nullable    = false
  validation {
    condition     = contains(["userDefinedRouting", "userAssignedNATGateway", "loadBalancer"], var.outbound_type)
    error_message = "Choose userDefinedRouting, userAssignedNATGateway or loadBalancer. managedNATGateway needs an AKS-managed virtual network."
  }
}

variable "system_node_pool" {
  type = object({
    vm_size   = string
    min_count = optional(number, 3)
    max_count = optional(number, 5)
  })
  nullable = false
  validation {
    condition     = var.system_node_pool.min_count >= 3 && var.system_node_pool.max_count >= var.system_node_pool.min_count
    error_message = "The system pool needs at least three nodes and max_count not below min_count."
  }
}

variable "user_node_pool" {
  type = object({
    vm_size   = string
    min_count = optional(number, 2)
    max_count = optional(number, 5)
  })
  nullable = false
  validation {
    condition     = var.user_node_pool.min_count >= 2 && var.user_node_pool.max_count >= var.user_node_pool.min_count
    error_message = "The user pool needs at least two nodes and max_count not below min_count."
  }
}

variable "availability_zones" {
  description = "Zones for the node pools. Use an empty list only in a region without zones."
  type        = list(string)
  default     = ["1", "2", "3"]
  nullable    = false
}

variable "sku_tier" {
  type     = string
  default  = "Standard"
  nullable = false
  validation {
    condition     = contains(["Standard", "Premium"], var.sku_tier)
    error_message = "Use Standard or Premium; the Free tier has no uptime SLA."
  }
}

variable "defender_workspace_id" {
  description = "Log Analytics workspace for Defender for Containers, or null. Has a charge."
  type        = string
  default     = null
}

variable "diagnostic_settings" {
  description = "Passed to the Azure Verified Module. Empty means none. Resource logs have a charge; kube-audit is left out by default. To use log_groups, set log_categories = []."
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
  validation {
    condition     = alltrue([for s in values(var.diagnostic_settings) : length(s.log_categories) == 0 || length(s.log_groups) == 0])
    error_message = "Use log_categories or log_groups, not both. To use log_groups, set log_categories = []."
  }
}

variable "lock" {
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = null
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "Only CanNotDelete is supported."
  }
}

variable "enable_telemetry" {
  description = "Azure Verified Module usage telemetry. The module's own default is true."
  type        = bool
  default     = false
  nullable    = false
}
