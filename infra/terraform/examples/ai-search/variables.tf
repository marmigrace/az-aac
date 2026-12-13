variable "location" {
  description = "Approved Azure region code."
  type        = string
  nullable    = false
}

variable "name" {
  description = "Unique service name and DNS label."
  type        = string
  nullable    = false
}

variable "partitions" {
  description = "Number of partitions for the S1 service."
  type        = number
  nullable    = false
}

variable "replicas" {
  description = "Number of replicas for the S1 service."
  type        = number
  nullable    = false
}

variable "resource_group_name" {
  description = "Existing, dedicated resource group."
  type        = string
  nullable    = false
}

variable "subscription_id" {
  description = "Azure subscription used by this isolated example."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "Supply a single GUID."
  }
}

variable "tags" {
  description = "Approved allocation and classification values."
  type        = map(string)
  nullable    = false
}
