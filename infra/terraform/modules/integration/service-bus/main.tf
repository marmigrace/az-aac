terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    # Used by the Azure Verified Module.
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.14, < 5.0"
    }
  }
}

locals {
  # SB-STD-002: public network access is off. With no IP or virtual network rule,
  # the Microsoft module rejects the default action Deny, so the module sends
  # Allow, which has no effect while public access is off. A change that opens a
  # public path must send Deny with at least one rule.
  network_rule_config = {
    default_action           = "Allow"
    trusted_services_allowed = var.trusted_service_access_enabled
    cidr_or_ip_rules         = []
    network_rules            = []
  }

  private_endpoints = {
    namespace = {
      name                          = "pep-${var.name}"
      subnet_resource_id            = var.private_endpoint_subnet_id
      private_dns_zone_resource_ids = [var.private_dns_zone_id]
      tags                          = var.tags
    }
  }

  # SB-STD-005: only the Data Sender and Data Receiver roles are accepted.
  role_assignments = {
    for key, assignment in var.role_assignments : key => {
      principal_id               = assignment.principal_id
      role_definition_id_or_name = assignment.role
    }
  }

  # SB-STD-012: auto_delete_on_idle is never passed on, so it stays off.
  queues = {
    for name, queue in var.queues : name => {
      max_delivery_count                   = queue.max_delivery_count
      dead_lettering_on_message_expiration = queue.dead_lettering_on_message_expiration
      default_message_ttl                  = queue.default_message_ttl
      auto_delete_on_idle                  = null
      role_assignments = {
        for key, assignment in queue.role_assignments : key => {
          principal_id               = assignment.principal_id
          role_definition_id_or_name = assignment.role
        }
      }
    }
  }

  topics = {
    for name, topic in var.topics : name => {
      default_message_ttl = topic.default_message_ttl
      auto_delete_on_idle = null
      subscriptions = {
        for sub_name, subscription in topic.subscriptions : sub_name => {
          max_delivery_count                   = subscription.max_delivery_count
          dead_lettering_on_message_expiration = subscription.dead_lettering_on_message_expiration
          default_message_ttl                  = subscription.default_message_ttl
          auto_delete_on_idle                  = null
        }
      }
      role_assignments = {
        for key, assignment in topic.role_assignments : key => {
          principal_id               = assignment.principal_id
          role_definition_id_or_name = assignment.role
        }
      }
    }
  }

  # SB-STD-008: both log categories, to the Log Analytics workspace supplied.
  diagnostic_settings = {
    workspace = {
      workspace_resource_id = var.diagnostic_workspace_id
      log_categories        = ["OperationalLogs", "RuntimeAuditLogs"]
      log_groups            = []
      metric_categories     = ["AllMetrics"]
    }
  }

  # SB-STD-009: one alert per signal. The thresholds are the adopter's. The
  # window, frequency and severity are repository choices.
  alerts = {
    ActiveMessages       = { threshold = var.alert_thresholds.active_messages, aggregation = "Maximum" }
    DeadletteredMessages = { threshold = var.alert_thresholds.dead_lettered_messages, aggregation = "Maximum" }
    Size                 = { threshold = var.alert_thresholds.size_bytes, aggregation = "Maximum" }
    ServerErrors         = { threshold = var.alert_thresholds.server_errors, aggregation = "Total" }
    ThrottledRequests    = { threshold = var.alert_thresholds.throttled_requests, aggregation = "Total" }
    NamespaceCpuUsage    = { threshold = var.alert_thresholds.cpu_percent, aggregation = "Maximum" }
    NamespaceMemoryUsage = { threshold = var.alert_thresholds.memory_percent, aggregation = "Maximum" }
  }
}

module "namespace" {
  source  = "Azure/avm-res-servicebus-namespace/azurerm"
  version = "0.5.0"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags

  sku                           = "Premium"
  capacity                      = var.capacity
  minimum_tls_version           = "1.2"
  public_network_access_enabled = false
  local_auth_enabled            = false
  network_rule_config           = local.network_rule_config
  private_endpoints             = local.private_endpoints

  queues              = local.queues
  topics              = local.topics
  role_assignments    = local.role_assignments
  diagnostic_settings = local.diagnostic_settings

  lock             = var.lock
  enable_telemetry = var.enable_telemetry
}

resource "azurerm_monitor_metric_alert" "this" {
  for_each = local.alerts

  name                = "alert-${var.name}-${lower(each.key)}"
  resource_group_name = var.resource_group_name
  scopes              = [module.namespace.resource_id]
  description         = "SB-STD-009: ${each.key} on ${var.name}."
  severity            = 2
  frequency           = "PT5M"
  window_size         = "PT15M"
  tags                = var.tags

  criteria {
    metric_namespace = "Microsoft.ServiceBus/namespaces"
    metric_name      = each.key
    aggregation      = each.value.aggregation
    operator         = "GreaterThan"
    threshold        = each.value.threshold
  }

  action {
    action_group_id = var.action_group_id
  }
}
