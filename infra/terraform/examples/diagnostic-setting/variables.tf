variable "subscription_id" {
  description = "Target subscription ID for the example root."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", var.subscription_id)) && startswith(lower(var.resource_id), "/subscriptions/${lower(var.subscription_id)}/") && startswith(lower(var.workspace_id), "/subscriptions/${lower(var.subscription_id)}/")
    error_message = "Supply a subscription GUID matching all referenced resources."
  }
}

variable "name" {
  description = "New diagnostic setting name."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,38}[a-z0-9]$", var.name))
    error_message = "Use 3 to 40 lower-case letters, digits or internal hyphens. Start with a letter."
  }
}

variable "resource_id" {
  description = "Existing Key Vault."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[a-z0-9_().-]{1,90}/providers/Microsoft[.]KeyVault/vaults/[a-z][a-z0-9-]{1,22}[a-z0-9]$", var.resource_id)) && !strcontains(basename(var.resource_id), "--")
    error_message = "Use the full resource ID of the approved existing key vault."
  }
}

variable "workspace_id" {
  description = "Existing Log Analytics workspace."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("(?i)^/subscriptions/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/resourceGroups/[a-z0-9_().-]{1,90}/providers/Microsoft[.]OperationalInsights/workspaces/[a-z0-9][a-z0-9-]{2,61}[a-z0-9]$", var.workspace_id))
    error_message = "Use the full resource ID of the approved existing log analytics workspace."
  }
}
