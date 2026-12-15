locals {
  audit = {
    resource_id      = var.resource_id
    workspace_id     = var.workspace_id
    log_categories   = ["AuditEvent"]
    destination_type = "Dedicated"
  }
}
module "this" {
  source = "../../modules/management/diagnostic-setting"

  enabled                        = true
  name                           = var.name
  resource_id                    = local.audit.resource_id
  workspace_id                   = local.audit.workspace_id
  log_categories                 = local.audit.log_categories
  log_analytics_destination_type = local.audit.destination_type
}
