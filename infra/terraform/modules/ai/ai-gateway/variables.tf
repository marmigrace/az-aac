variable "api_management_id" {
  description = "Resource ID of the existing internal classic gateway."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/resourceGroups/[A-Za-z0-9_.()-]{1,90}/providers/Microsoft[.]ApiManagement/service/[a-z0-9][a-z0-9-]{0,48}[a-z0-9]$", var.api_management_id))
    error_message = "Check the documented format for api_management_id."
  }
}

variable "api_name" {
  description = "Existing isolated API identifier, with a single unpublished POST operation."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_-]{0,62}$", var.api_name))
    error_message = "Check the documented format for api_name."
  }
}

variable "api_version" {
  description = "Approved dated stable data-plane API version."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.api_version)) && can(timeadd("${var.api_version}T00:00:00Z", "0s"))
    error_message = "Check the documented format for api_version."
  }
}

variable "audience" {
  description = "Expected token audience, the API application GUID."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.audience))
    error_message = "Supply a single GUID."
  }
}

variable "backend_host" {
  description = "Owner-verified private Azure OpenAI hostname in Azure public cloud."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{0,61}[a-z0-9][.]openai[.]azure[.]com$", var.backend_host))
    error_message = "Check the documented format for backend_host."
  }
}

variable "calls_per_day" {
  description = "Renewable 86400 second call quota for the same client."
  type        = number
  nullable    = false
  validation {
    condition     = var.calls_per_day >= var.calls_per_minute && floor(var.calls_per_day) == var.calls_per_day && var.calls_per_day <= 2147483647
    error_message = "Use a whole daily quota no smaller than the per-minute limit."
  }
}

variable "calls_per_minute" {
  description = "Request rate per client and API."
  type        = number
  nullable    = false
  validation {
    condition     = var.calls_per_minute >= 1 && floor(var.calls_per_minute) == var.calls_per_minute && var.calls_per_minute <= 2147483647
    error_message = "Use a positive whole request count within a signed integer."
  }
}

variable "client_id" {
  description = "Only application allowed to invoke this profile."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.client_id))
    error_message = "Supply a single GUID."
  }
}

variable "deployment_name" {
  description = "Reviewed model deployment for chat completions."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_-]{0,62}$", var.deployment_name))
    error_message = "Check the documented format for deployment_name."
  }
}

variable "tenant_id" {
  description = "Allowed Microsoft Entra tenant."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.tenant_id))
    error_message = "Supply a single GUID."
  }
}
