variable "subscription_id" {
  type     = string
  nullable = false
}

variable "name" {
  description = "Identity name. The module validates it."
  type        = string
  nullable    = false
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

# Optional. Defaults match the module, which also validates the values.

variable "federated_credentials" {
  type = list(object({
    name    = string
    issuer  = string
    subject = string
  }))
  default  = []
  nullable = false
}

variable "lock" {
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = {}
}
