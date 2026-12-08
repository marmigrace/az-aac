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
}
