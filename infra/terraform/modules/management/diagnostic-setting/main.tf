terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
}

# One named setting on a resource that already exists. The target is only read
# by ID and is never created, changed or deleted here.
resource "azurerm_monitor_diagnostic_setting" "this" {
  count = var.enabled ? 1 : 0

  name                           = var.name
  target_resource_id             = var.resource_id
  log_analytics_workspace_id     = var.workspace_id
  log_analytics_destination_type = var.log_analytics_destination_type

  dynamic "enabled_log" {
    for_each = toset(var.log_categories)
    content {
      category = enabled_log.value
    }
  }

  dynamic "enabled_log" {
    for_each = toset(var.category_groups)
    content {
      category_group = enabled_log.value
    }
  }

  dynamic "enabled_metric" {
    for_each = toset(var.metric_categories)
    content {
      category = enabled_metric.value
    }
  }
}
