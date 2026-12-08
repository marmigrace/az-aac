variable "subscription_id" {
  description = "Target subscription ID, supplied securely at runtime."
  type        = string
}

variable "name" {
  description = "Globally unique ACR name."
  type        = string
}

variable "resource_group_name" {
  description = "Existing resource group name."
  type        = string
}

variable "location" {
  description = "Azure region."
  type        = string
}

variable "tags" {
  description = "Approved GR-003 tags."
  type        = map(string)
}
