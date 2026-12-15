# IDs are placeholders. Mock providers make no Azure calls.
#
# Runs that prove a requirement use command = apply against mock providers, so
# the planned values of the namespace, its private endpoint, lock, role
# assignments and diagnostic setting are readable through the Azure Verified
# Module outputs. With command = plan those values are unknown. Nothing is
# created in Azure.
#
# SB-STD-012 (auto-delete on idle off) is read from the planned queues, topics
# and subscriptions. A topic or subscription keeps null when the module sends no
# value. The provider fills a queue's value in itself, so the mock gives a queue
# the sentinel "mock-azure-default" when the module sends none. Any other value
# means the module sent one. The mock cannot show what Azure itself holds.
#
# SB-STD-007 (a region with availability zones) cannot be proved here. A test
# cannot know which regions have zones, so SB_STD_007 proves only that the
# namespace is planned in the region the adopter supplied.
mock_provider "azurerm" {
  mock_resource "azurerm_servicebus_namespace" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ServiceBus/namespaces/sbns-example-test-example-region-001"
    }
  }
  mock_resource "azurerm_servicebus_queue" {
    defaults = {
      auto_delete_on_idle = "mock-azure-default"
      id                  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ServiceBus/namespaces/sbns-example-test-example-region-001/queues/sbq"
    }
  }
  mock_resource "azurerm_servicebus_topic" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ServiceBus/namespaces/sbns-example-test-example-region-001/topics/sbt"
    }
  }
}
mock_provider "azapi" {}

variables {
  name                = "sbns-example-test-example-region-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  capacity            = 1
  queues = {
    sbq-orders-test-example-region-001 = {}
  }
  topics = {
    sbt-events-test-example-region-001 = {
      subscriptions = { sbs-billing-test-example-region-001 = {} }
    }
  }
  role_assignments = {
    publisher = {
      principal_id = "00000000-0000-0000-0000-000000000001"
      role         = "Azure Service Bus Data Sender"
    }
  }
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.servicebus.windows.net"
  diagnostic_workspace_id    = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
  action_group_id            = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Insights/actionGroups/ag-example-test-example-region-001"
  alert_thresholds = {
    active_messages        = 1000
    dead_lettered_messages = 1
    size_bytes             = 1000000000
    server_errors          = 1
    throttled_requests     = 1
    cpu_percent            = 70
    memory_percent         = 70
  }
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "SB_STD_001_premium_tier" {
  command = apply
  assert {
    condition     = module.namespace.resource.sku == "Premium"
    error_message = "SB-STD-001: the namespace must use the Premium tier."
  }
}

run "SB_STD_002_public_access_off" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.public_network_access_enabled) == false
    error_message = "SB-STD-002: public network access must be off."
  }
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rule_set[0].public_network_access_enabled) == false
    error_message = "SB-STD-002: public network access must be off in the network rule set."
  }
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rule_set[0].default_action) == "Allow"
    error_message = "SB-STD-002: with no public path, send the default action Azure holds (Allow), or the module rejects the plan."
  }
}

run "SB_STD_002_trusted_service_bypass_off" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rule_set[0].trusted_services_allowed) == false
    error_message = "SB-STD-002: the trusted Microsoft services bypass must be off."
  }
}

run "SB_STD_002_trusted_service_bypass_follows_exception" {
  command = apply
  variables { trusted_service_access_enabled = true }
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rule_set[0].trusted_services_allowed) == true
    error_message = "SB-STD-002: an approved exception must be able to turn the bypass on."
  }
}

run "SB_STD_003_private_endpoint_with_private_dns" {
  command = apply
  assert {
    condition     = length(module.namespace.resource_private_endpoints) == 1
    error_message = "SB-STD-003: expected exactly one private endpoint."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.resource_private_endpoints) : pe.subnet_id == var.private_endpoint_subnet_id])
    error_message = "SB-STD-003: the private endpoint must use the subnet supplied."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.resource_private_endpoints) : contains(pe.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id)])
    error_message = "SB-STD-003: the private endpoint must register in the private DNS zone supplied."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.resource_private_endpoints) : contains(pe.private_service_connection[0].subresource_names, "namespace")])
    error_message = "SB-STD-003: the private endpoint must target the namespace sub-resource."
  }
}

run "SB_STD_004_local_authentication_off" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.local_auth_enabled) == false
    error_message = "SB-STD-004: shared access signature keys must be off."
  }
}

run "SB_STD_005_only_sender_and_receiver_roles" {
  command = apply
  variables {
    role_assignments = {
      publisher = { principal_id = "00000000-0000-0000-0000-000000000001", role = "Azure Service Bus Data Sender" }
      consumer  = { principal_id = "00000000-0000-0000-0000-000000000002", role = "Azure Service Bus Data Receiver" }
    }
  }
  assert {
    condition     = length(module.namespace.resource_role_assignments) == 2
    error_message = "SB-STD-005: expected one role assignment per entry."
  }
  assert {
    condition     = alltrue([for ra in values(module.namespace.resource_role_assignments) : contains(["Azure Service Bus Data Sender", "Azure Service Bus Data Receiver"], ra.role_definition_name)])
    error_message = "SB-STD-005: only the Data Sender and Data Receiver roles may be assigned."
  }
}

run "SB_STD_005_queue_role_is_narrower_than_namespace" {
  command = apply
  variables {
    role_assignments = {}
    queues = {
      sbq-orders-test-example-region-001 = {
        role_assignments = {
          worker = { principal_id = "00000000-0000-0000-0000-000000000003", role = "Azure Service Bus Data Receiver" }
        }
      }
    }
  }
  assert {
    condition     = alltrue([for ra in values(module.namespace.resource_role_assignments) : ra.role_definition_name == "Azure Service Bus Data Receiver" && endswith(ra.scope, "/queues/sbq")])
    error_message = "SB-STD-005: a queue role assignment must be scoped to the queue."
  }
}

run "SB_STD_005_data_owner_rejected" {
  command = plan
  variables {
    role_assignments = {
      admin = { principal_id = "00000000-0000-0000-0000-000000000004", role = "Azure Service Bus Data Owner" }
    }
  }
  expect_failures = [var.role_assignments]
}

run "SB_STD_005_queue_data_owner_rejected" {
  command = plan
  variables {
    queues = {
      sbq-orders-test-example-region-001 = {
        role_assignments = {
          admin = { principal_id = "00000000-0000-0000-0000-000000000004", role = "Azure Service Bus Data Owner" }
        }
      }
    }
  }
  expect_failures = [var.queues]
}

run "SB_STD_006_minimum_tls_1_2" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.minimum_tls_version) == "1.2"
    error_message = "SB-STD-006: minimum TLS must be 1.2."
  }
}

run "SB_STD_007_namespace_in_the_supplied_region" {
  command = apply
  assert {
    condition     = module.namespace.resource.location == var.location
    error_message = "SB-STD-007: the namespace must be planned in the region the adopter supplied. The adopter must pick one with availability zones."
  }
}

run "SB_STD_008_logs_sent_to_log_analytics" {
  command = apply
  assert {
    condition     = length(module.namespace.resource_diagnostic_settings) == 1
    error_message = "SB-STD-008: expected one diagnostic setting."
  }
  assert {
    condition     = alltrue([for ds in values(module.namespace.resource_diagnostic_settings) : ds.log_analytics_workspace_id == var.diagnostic_workspace_id])
    error_message = "SB-STD-008: the diagnostic setting must send to the workspace supplied."
  }
  assert {
    condition     = alltrue([for ds in values(module.namespace.resource_diagnostic_settings) : toset([for log in ds.enabled_log : log.category]) == toset(["OperationalLogs", "RuntimeAuditLogs"])])
    error_message = "SB-STD-008: send OperationalLogs and RuntimeAuditLogs."
  }
}

run "SB_STD_009_alerts_with_action_group" {
  command = plan
  assert {
    condition = toset([for alert in values(azurerm_monitor_metric_alert.this) : alert.criteria[0].metric_name]) == toset([
      "ActiveMessages", "DeadletteredMessages", "Size", "ServerErrors", "ThrottledRequests", "NamespaceCpuUsage", "NamespaceMemoryUsage"
    ])
    error_message = "SB-STD-009: alert on active and dead-letter counts, size, server errors, throttling, CPU and memory."
  }
  assert {
    condition     = alltrue([for alert in values(azurerm_monitor_metric_alert.this) : alert.criteria[0].metric_namespace == "Microsoft.ServiceBus/namespaces"])
    error_message = "SB-STD-009: each alert must read the Service Bus namespace metrics."
  }
  assert {
    condition     = alltrue([for alert in values(azurerm_monitor_metric_alert.this) : one([for action in alert.action : action.action_group_id]) == var.action_group_id])
    error_message = "SB-STD-009: each alert must notify the action group supplied."
  }
}

run "SB_STD_009_thresholds_come_from_the_adopter" {
  command = plan
  variables {
    alert_thresholds = {
      active_messages        = 5
      dead_lettered_messages = 6
      size_bytes             = 7
      server_errors          = 8
      throttled_requests     = 9
      cpu_percent            = 10
      memory_percent         = 11
    }
  }
  assert {
    condition     = azurerm_monitor_metric_alert.this["ActiveMessages"].criteria[0].threshold == 5 && azurerm_monitor_metric_alert.this["NamespaceMemoryUsage"].criteria[0].threshold == 11
    error_message = "SB-STD-009: thresholds are the adopter's, so the module must use the values supplied."
  }
}

run "SB_STD_010_can_not_delete_lock" {
  command = apply
  assert {
    condition     = anytrue([for lock in values(module.namespace.resource_locks) : lock.scope == module.namespace.resource_id && lock.lock_level == "CanNotDelete"])
    error_message = "SB-STD-010: the namespace needs a CanNotDelete lock."
  }
  assert {
    condition     = alltrue([for lock in values(module.namespace.resource_locks) : lock.lock_level == "CanNotDelete"])
    error_message = "SB-STD-010: every lock must be CanNotDelete."
  }
}

run "SB_STD_010_lock_null_drops_the_lock" {
  command = apply
  variables { lock = null }
  assert {
    condition     = length(module.namespace.resource_locks) == 0
    error_message = "SB-STD-010: an explicit null (approved exception) must drop the lock."
  }
}

run "SB_STD_010_read_only_lock_rejected" {
  command = plan
  variables { lock = { kind = "ReadOnly" } }
  expect_failures = [var.lock]
}

run "SB_STD_011_namespace_and_private_endpoint_tagged" {
  command = apply
  assert {
    condition     = alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(nonsensitive(module.namespace.resource.tags)[key])) > 0, false)])
    error_message = "SB-STD-011: the namespace needs non-blank cost_centre, owner, environment and data_classification tags."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.resource_private_endpoints) : alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(pe.tags[key])) > 0, false)])])
    error_message = "SB-STD-011: the private endpoint needs the same tags."
  }
}

run "SB_STD_011_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "SB_STD_012_auto_delete_on_idle_left_off" {
  command = apply
  assert {
    condition     = length(module.namespace.resource_queues) == 1 && alltrue([for queue in values(module.namespace.resource_queues) : queue.auto_delete_on_idle == "mock-azure-default"])
    error_message = "SB-STD-012: no queue may delete itself when idle."
  }
  assert {
    condition     = length(module.namespace.resource_topics) == 1 && alltrue([for topic in values(module.namespace.resource_topics) : topic.auto_delete_on_idle == null])
    error_message = "SB-STD-012: no topic may delete itself when idle."
  }
  assert {
    condition     = length(module.namespace.resource_topics_subscriptions) == 1 && alltrue([for sub in values(module.namespace.resource_topics_subscriptions) : sub.auto_delete_on_idle == null])
    error_message = "SB-STD-012: no subscription may delete itself when idle."
  }
}

# Version 2 requirement IDs. The runs below carry the IDs that replaced parts of
# the version 1 lines above, so each requirement has a run of its own name.

run "SB_STD_013_trusted_service_bypass_off" {
  command = apply
  assert {
    condition     = nonsensitive(module.namespace.resource.network_rule_set[0].trusted_services_allowed) == false
    error_message = "SB-STD-013: the trusted services bypass must be off."
  }
}

run "SB_STD_014_private_dns_zone_group_on_the_private_endpoint" {
  command = apply
  assert {
    condition     = length(module.namespace.resource_private_endpoints) == 1
    error_message = "SB-STD-014: expected exactly one private endpoint."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.resource_private_endpoints) : length(pe.private_dns_zone_group) == 1 && contains(pe.private_dns_zone_group[0].private_dns_zone_ids, var.private_dns_zone_id)])
    error_message = "SB-STD-014: the private endpoint needs a DNS zone group that links the private DNS zone supplied."
  }
}

run "SB_STD_016_roles_at_namespace_scope_or_narrower" {
  command = apply
  variables {
    role_assignments = {
      publisher = { principal_id = "00000000-0000-0000-0000-000000000001", role = "Azure Service Bus Data Sender" }
    }
    queues = {
      sbq-orders-test-example-region-001 = {
        role_assignments = {
          worker = { principal_id = "00000000-0000-0000-0000-000000000003", role = "Azure Service Bus Data Receiver" }
        }
      }
    }
  }
  assert {
    condition     = length(module.namespace.resource_role_assignments) == 2
    error_message = "SB-STD-016: expected the namespace and the queue role assignment."
  }
  assert {
    condition     = alltrue([for ra in values(module.namespace.resource_role_assignments) : startswith(ra.scope, module.namespace.resource_id)])
    error_message = "SB-STD-016: every data role must sit at the namespace or below it, never at resource group, subscription or management group scope."
  }
}

run "SB_STD_017_queue_and_topic_roles_narrower_than_namespace" {
  command = apply
  variables {
    role_assignments = {}
    queues = {
      sbq-orders-test-example-region-001 = {
        role_assignments = {
          worker = { principal_id = "00000000-0000-0000-0000-000000000003", role = "Azure Service Bus Data Receiver" }
        }
      }
    }
    topics = {
      sbt-events-test-example-region-001 = {
        role_assignments = {
          sender = { principal_id = "00000000-0000-0000-0000-000000000005", role = "Azure Service Bus Data Sender" }
        }
      }
    }
  }
  assert {
    condition     = length(module.namespace.resource_role_assignments) == 2
    error_message = "SB-STD-017: expected one queue and one topic role assignment."
  }
  assert {
    condition     = anytrue([for ra in values(module.namespace.resource_role_assignments) : endswith(ra.scope, "/queues/sbq") && ra.role_definition_name == "Azure Service Bus Data Receiver"])
    error_message = "SB-STD-017: the queue role must be scoped to the queue."
  }
  assert {
    condition     = anytrue([for ra in values(module.namespace.resource_role_assignments) : endswith(ra.scope, "/topics/sbt") && ra.role_definition_name == "Azure Service Bus Data Sender"])
    error_message = "SB-STD-017: the topic role must be scoped to the topic."
  }
}

run "SB_STD_018_runtime_audit_logs_enabled" {
  command = apply
  assert {
    condition     = length(module.namespace.resource_diagnostic_settings) == 1
    error_message = "SB-STD-018: expected one diagnostic setting."
  }
  assert {
    condition     = alltrue([for ds in values(module.namespace.resource_diagnostic_settings) : contains([for log in ds.enabled_log : log.category], "RuntimeAuditLogs")])
    error_message = "SB-STD-018: the diagnostic setting must enable RuntimeAuditLogs."
  }
  assert {
    condition     = alltrue([for ds in values(module.namespace.resource_diagnostic_settings) : ds.log_analytics_workspace_id == var.diagnostic_workspace_id])
    error_message = "SB-STD-018: RuntimeAuditLogs must go to the workspace supplied."
  }
}

run "SB_STD_019_cpu_and_memory_alerts_use_adopter_thresholds" {
  command = plan
  variables {
    alert_thresholds = {
      active_messages        = 5
      dead_lettered_messages = 6
      size_bytes             = 7
      server_errors          = 8
      throttled_requests     = 9
      cpu_percent            = 83
      memory_percent         = 91
    }
  }
  assert {
    condition     = azurerm_monitor_metric_alert.this["NamespaceCpuUsage"].criteria[0].metric_name == "NamespaceCpuUsage" && azurerm_monitor_metric_alert.this["NamespaceCpuUsage"].criteria[0].threshold == 83
    error_message = "SB-STD-019: alert on NamespaceCpuUsage at the CPU threshold supplied."
  }
  assert {
    condition     = azurerm_monitor_metric_alert.this["NamespaceMemoryUsage"].criteria[0].metric_name == "NamespaceMemoryUsage" && azurerm_monitor_metric_alert.this["NamespaceMemoryUsage"].criteria[0].threshold == 91
    error_message = "SB-STD-019: alert on NamespaceMemoryUsage at the memory threshold supplied."
  }
}

run "SB_STD_021_every_alert_routes_to_the_action_group" {
  command = plan
  variables {
    action_group_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Insights/actionGroups/ag-other-test-example-region-001"
  }
  assert {
    condition     = length(azurerm_monitor_metric_alert.this) == 7
    error_message = "SB-STD-021: expected the seven Service Bus alerts."
  }
  assert {
    condition     = alltrue([for alert in values(azurerm_monitor_metric_alert.this) : length(alert.action) == 1 && one([for action in alert.action : action.action_group_id]) == var.action_group_id])
    error_message = "SB-STD-021: every alert must name the action group supplied."
  }
}

run "SB_STD_022_private_endpoint_tagged" {
  command = apply
  assert {
    condition     = length(module.namespace.resource_private_endpoints) == 1
    error_message = "SB-STD-022: expected exactly one private endpoint."
  }
  assert {
    condition     = alltrue([for pe in values(module.namespace.resource_private_endpoints) : alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] : try(length(trimspace(pe.tags[key])) > 0 && pe.tags[key] == var.tags[key], false)])])
    error_message = "SB-STD-022: the private endpoint needs non-blank cost_centre, owner, environment and data_classification tags that match the tags supplied."
  }
}

# Input rules.

run "premium_capacity_not_sold_rejected" {
  command = plan
  variables { capacity = 3 }
  expect_failures = [var.capacity]
}

run "premium_capacity_sixteen_accepted" {
  command = apply
  variables { capacity = 16 }
  assert {
    condition     = nonsensitive(module.namespace.resource.capacity) == 16
    error_message = "Premium takes 1, 2, 4, 8 or 16 messaging units."
  }
}
