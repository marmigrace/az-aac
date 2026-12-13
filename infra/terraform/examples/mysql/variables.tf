variable "name" {
  type        = string
  nullable    = false
  description = "Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter."
}

variable "resource_group_name" {
  type        = string
  nullable    = false
  description = "Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens."
}

variable "location" {
  type        = string
  nullable    = false
  description = "Supply an approved Azure region code in lower case."
}

variable "tags" {
  type        = map(string)
  nullable    = false
  description = "Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case."
}

variable "delegated_subnet_id" {
  type        = string
  nullable    = false
  description = "Use the dedicated delegated MySQL subnet in this subscription."
}

variable "private_dns_zone_id" {
  type        = string
  nullable    = false
  description = "Supply the existing private.mysql.database.azure.com DNS zone ID."
}

variable "bootstrap_login" {
  type        = string
  nullable    = false
  description = "Enter a distinct administrator name of 5 to 24 lower-case letters or digits starting with a letter."
}

variable "bootstrap_password" {
  type        = string
  nullable    = false
  description = "Inject an ephemeral bootstrap secret of 16 to 32 characters from a protected secret provider."
  sensitive   = true
  ephemeral   = true
}

variable "password_revision" {
  type        = number
  nullable    = false
  description = "Supply a positive whole rotation revision of up to 999999."
}

variable "retention_days" {
  type        = number
  nullable    = false
  description = "Select 7 to 35 whole days to cover the recovery window."
}

variable "subscription_id" {
  type        = string
  nullable    = false
  description = "Use the approved deployment subscription ID."
  validation {
    condition     = can(regex("(?i)^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$", var.subscription_id))
    error_message = "Supply a subscription GUID."
  }
  validation {
    condition     = startswith(lower(var.delegated_subnet_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Use delegated_subnet_id in the deployment subscription."
  }
}
