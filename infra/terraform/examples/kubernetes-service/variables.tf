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
