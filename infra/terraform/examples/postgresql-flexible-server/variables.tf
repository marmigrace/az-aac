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

variable "tags" {
  type     = map(string)
  nullable = false
}

variable "sku_name" {
  type     = string
  nullable = false
}

variable "server_version" {
  type     = string
  nullable = false
}

variable "storage_mb" {
  type     = number
  nullable = false
}

variable "entra_administrator" {
  type = object({
    tenant_id      = string
    object_id      = string
    principal_name = string
    principal_type = optional(string, "Group")
  })
  nullable = false
}

variable "private_endpoint_subnet_id" {
  type     = string
  nullable = false
}

variable "private_dns_zone_id" {
  type     = string
  nullable = false
}
