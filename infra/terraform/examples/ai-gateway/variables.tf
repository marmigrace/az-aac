variable "api_management_id" {
  description = "Resource ID of the existing internal classic gateway."
  type        = string
  nullable    = false
  validation {
    condition     = try(lower(split("/", var.api_management_id)[2]) == lower(var.subscription_id), false)
    error_message = "The gateway and the provider must use the same subscription."
  }
}

variable "api_name" {
  description = "Existing isolated API identifier, with a single unpublished POST operation."
  type        = string
  nullable    = false
}

variable "api_version" {
  description = "Approved dated stable data-plane API version."
  type        = string
  nullable    = false
}

variable "audience" {
  description = "Expected token audience, the API application GUID."
  type        = string
  nullable    = false
}

variable "backend_host" {
  description = "Owner-verified private Azure OpenAI hostname in Azure public cloud."
  type        = string
  nullable    = false
}

variable "calls_per_day" {
  description = "Renewable 86400 second call quota for the same client."
  type        = number
  nullable    = false
}

variable "calls_per_minute" {
  description = "Request rate per client and API."
  type        = number
  nullable    = false
}

variable "client_id" {
  description = "Only application allowed to invoke this profile."
  type        = string
  nullable    = false
}

variable "deployment_name" {
  description = "Reviewed model deployment for chat completions."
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

variable "tenant_id" {
  description = "Allowed Microsoft Entra tenant."
  type        = string
  nullable    = false
}
