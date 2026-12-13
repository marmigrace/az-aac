variable "subscription_id" {
  description = "Subscription containing the target resource groups."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "Supply the subscription ID as a GUID."
  }
}

variable "name" {
  description = "New security group name."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Existing resource group."
  type        = string
  nullable    = false
}

variable "subnet_cidr" {
  description = "Canonical IPv4 prefix of the single local workload subnet."
  type        = string
  nullable    = false
}

variable "peer_cidrs" {
  description = "Complete list of disjoint remote peer prefixes, including the hub where applicable."
  type        = list(string)
  nullable    = false
}

variable "rules" {
  description = "Approved one-way initiations. Each allow maps one pair of hosts and one destination port to a flow record. Supply [] to deny all listed peers."
  type = list(object({
    name             = string
    priority         = number
    direction        = string
    protocol         = string
    local_cidr       = string
    peer_cidr        = string
    destination_port = number
    flow_id          = string
  }))
  nullable = false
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
