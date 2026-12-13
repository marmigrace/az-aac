variable "subscription_id" {
  description = "Subscription containing the target resource groups."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "Supply the subscription ID as a GUID."
  }
}

variable "spokes" {
  description = "Exactly source and destination, each naming a new table, its existing resource group and the local subnet prefix."
  type = map(object({
    name                = string
    resource_group_name = string
    subnet_cidr         = string
  }))
  nullable = false
}

variable "next_hop_ip_address" {
  description = "Private appliance IPv4 address reachable directly from both workload subnets."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Owner-selected Azure region."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Cost and ownership tags for every managed resource."
  type        = map(string)
  nullable    = false
}
