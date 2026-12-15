variable "location" {
  description = "Approved Azure region code."
  type        = string
  nullable    = false
}

variable "model" {
  description = "Explicit opt-in to a chargeable, approved OpenAI Standard deployment. Leave null to omit it."
  type        = object({ deployment_name = string, name = string, version = string, capacity = number, rai_policy_name = string })
  default     = null
}

variable "name" {
  description = "Unique service name and DNS label."
  type        = string
  nullable    = false
}

variable "project_name" {
  description = "Project in this account."
  type        = string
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
