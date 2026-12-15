variable "name" {
  description = "Workspace name, unique within the resource group."
  type        = string
  nullable    = false
}

variable "parent_id" {
  description = "Resource ID of an existing resource group."
  type        = string
  nullable    = false
}

variable "location" {
  type     = string
  nullable = false
}

variable "retention_in_days" {
  description = "Workspace default retention in days, from 30 to 730. Input from the adopting organisation. A workspace below 30 days was rejected when the shared test workspace was created on 2026-12-09, not by this module, and Microsoft Learn is not yet checked. The 4-day minimum applies to each table, not the workspace. The upper limit of 730 is the verified table-level Analytics limit and is unverified at workspace level."
  type        = number
  nullable    = false
  validation {
    condition     = var.retention_in_days == floor(var.retention_in_days) && var.retention_in_days >= 30 && var.retention_in_days <= 730
    error_message = "Use a whole number of days from 30 to 730. Only tables accept less, down to 4."
  }
}

variable "daily_quota_gb" {
  description = "Daily cap in GB (LAW-STD-023). Null sets no cap. Collection of billable data stops at the cap, security data included, so LAW-STD-011 applies when it is set. Input from the adopting organisation, sized from expected daily volume."
  type        = number
  default     = null
  validation {
    condition     = var.daily_quota_gb == null ? true : var.daily_quota_gb > 0
    error_message = "Use a positive number of GB, or null for no cap."
  }
}

variable "public_network_access_for_query_enabled" {
  description = "Allow queries from the public internet. The standard default is false (LAW-STD-005). Set true only with an approved GR-001 exception."
  type        = bool
  default     = false
  nullable    = false
}

variable "public_network_access_for_ingestion_enabled" {
  description = "Allow senders on the public internet. The standard default is false (LAW-STD-006). Senders with no private path lose their logs, so check them first. Set true only with an approved GR-001 exception."
  type        = bool
  default     = false
  nullable    = false
}

variable "local_authentication_enabled" {
  description = "Allow shared-key authentication for ingestion and query. The standard default is false (LAW-STD-003). Senders that need a key lose their logs once it is false, so check them first."
  type        = bool
  default     = false
  nullable    = false
}

variable "resource_only_permissions_allowed" {
  description = "Let read access to a sending resource also grant read access to its logs. The standard default is false, which requires workspace permissions (LAW-STD-002)."
  type        = bool
  default     = false
  nullable    = false
}

variable "application_insights" {
  description = "Optional workspace-based Application Insights component that stores its data in this workspace. Null creates none. Local authentication and public ingestion and query are off, as for the workspace. The component is written here with azurerm, since the Azure Verified Module does not create one."
  type = object({
    name             = string
    application_type = optional(string, "web")
  })
  default = null
}

variable "tables" {
  description = "Per-table plan and retention (LAW-STD-018, LAW-STD-024). The key is arbitrary. name is the table name. plan is Analytics or Basic; Auxiliary is not supported by the Azure Verified Module's documented values. retention_in_days is read-only on Basic tables, so leave it out there. Empty changes no table. Shortening retention can remove data for good, so the approver must agree first."
  type = map(object({
    name                    = string
    plan                    = optional(string)
    retention_in_days       = optional(number)
    total_retention_in_days = optional(number)
  }))
  default  = {}
  nullable = false
  validation {
    condition     = alltrue([for t in values(var.tables) : t.plan == null ? true : contains(["Analytics", "Basic"], t.plan)])
    error_message = "Use Analytics or Basic as the table plan."
  }
  validation {
    condition     = alltrue([for t in values(var.tables) : t.plan != "Basic" || t.retention_in_days == null])
    error_message = "Basic tables have fixed analytics retention. Omit retention_in_days and set total_retention_in_days separately."
  }
  validation {
    condition     = alltrue([for t in values(var.tables) : (t.retention_in_days == null || t.total_retention_in_days == null) ? true : t.total_retention_in_days >= t.retention_in_days])
    error_message = "Table total_retention_in_days must not be less than retention_in_days."
  }
  validation {
    condition     = alltrue([for t in values(var.tables) : t.retention_in_days == null ? true : (t.retention_in_days >= 4 && t.retention_in_days <= 730)])
    error_message = "Table retention_in_days must be from 4 to 730. 4 days is the minimum Microsoft Learn gives for a table."
  }
}

variable "diagnostic_settings" {
  description = "Diagnostic settings on the workspace itself (LAW-STD-010). Send the query audit category to a destination your organisation approves. The category name Audit is unverified. Empty creates none. Whether the destination may be this workspace is the adopter's decision."
  type = map(object({
    name                        = optional(string)
    log_categories              = optional(set(string), [])
    log_groups                  = optional(set(string), ["allLogs"])
    metric_categories           = optional(set(string), ["AllMetrics"])
    workspace_resource_id       = optional(string)
    storage_account_resource_id = optional(string)
  }))
  default  = {}
  nullable = false
  validation {
    condition     = alltrue([for s in values(var.diagnostic_settings) : length(s.log_categories) == 0 || length(s.log_groups) == 0])
    error_message = "Use log_categories or log_groups, not both. To use log_categories, set log_groups = []."
  }
}

variable "lock" {
  description = "Resource lock on the workspace (LAW-STD-016). The default asks for a CanNotDelete lock. Set null only for a throwaway test workspace; a lock blocks an ordinary delete, so remove it through a reviewed plan before you delete the workspace."
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = {}
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "Only CanNotDelete is supported. ReadOnly would also block diagnostic settings and table changes."
  }
}

variable "tags" {
  type     = map(string)
  nullable = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 requires nonblank cost_centre, owner, environment and data_classification tags."
  }
}
