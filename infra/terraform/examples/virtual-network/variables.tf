variable "subscription_id" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.subscription_id)) > 0
    error_message = "Supply the subscription ID through a runtime input."
  }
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

variable "address_space" {
  type     = list(string)
  nullable = false
}

variable "tags" {
  type     = map(string)
  nullable = false
}

variable "subnets" {
  type = map(object({
    name             = string
    address_prefixes = list(string)
  }))
  default  = {}
  nullable = false
  validation {
    condition     = alltrue([for s in var.subnets : lower(s.name) != "azurebastionsubnet"])
    error_message = "This root cannot create AzureBastionSubnet: its network security group needs the Azure Bastion rules. Use the module with your own security group."
  }
}

variable "flow_log" {
  description = "Virtual network flow log, or null for none. Add workspace for traffic analytics."
  type = object({
    network_watcher_name                = string
    network_watcher_resource_group_name = string
    storage_account_id                  = string
    retention_days                      = number
    workspace = optional(object({
      workspace_id = string
      region       = string
      resource_id  = string
    }))
  })
  default = null
}
