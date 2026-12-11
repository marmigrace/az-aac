"""Pins the settings that the Service Bus module passes to its Azure Verified Module.

`terraform test` cannot read the arguments of a child module call, so these
tests read the HCL, as test_secure_module_settings.py does for the other
modules. Any added, removed or changed argument or local fails. Update the
expected values only after a security review of the change.
"""

from test_secure_module_settings import (
    TERRAFORM,
    assert_example_passes_every_input,
    blocks_in,
    body,
    expected,
    module_calls_and_locals,
)

MODULE = "modules/integration/service-bus"

SERVICE_BUS_CALL = expected(
    source='"Azure/avm-res-servicebus-namespace/azurerm"',
    version='"0.5.0"',
    name="var.name",
    resource_group_name="var.resource_group_name",
    location="var.location",
    tags="var.tags",
    sku='"Premium"',
    capacity="var.capacity",
    minimum_tls_version='"1.2"',
    public_network_access_enabled="false",
    local_auth_enabled="false",
    network_rule_config="local.network_rule_config",
    private_endpoints="local.private_endpoints",
    queues="local.queues",
    topics="local.topics",
    role_assignments="local.role_assignments",
    diagnostic_settings="local.diagnostic_settings",
    lock="var.lock",
    enable_telemetry="var.enable_telemetry",
)

SERVICE_BUS_LOCALS = expected(
    network_rule_config="""{
      default_action           = "Allow"
      trusted_services_allowed = var.trusted_service_access_enabled
      cidr_or_ip_rules         = []
      network_rules            = []
    }""",
    private_endpoints="""{
      namespace = {
        name                          = "pep-${var.name}"
        subnet_resource_id            = var.private_endpoint_subnet_id
        private_dns_zone_resource_ids = [var.private_dns_zone_id]
        tags                          = var.tags
      }
    }""",
    role_assignments="""{
      for key, assignment in var.role_assignments : key => {
        principal_id               = assignment.principal_id
        role_definition_id_or_name = assignment.role
      }
    }""",
    queues="""{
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
    }""",
    topics="""{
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
    }""",
    diagnostic_settings="""{
      workspace = {
        workspace_resource_id = var.diagnostic_workspace_id
        log_categories        = ["OperationalLogs", "RuntimeAuditLogs"]
        log_groups            = []
        metric_categories     = ["AllMetrics"]
      }
    }""",
    alerts="""{
      ActiveMessages       = { threshold = var.alert_thresholds.active_messages, aggregation = "Maximum" }
      DeadletteredMessages = { threshold = var.alert_thresholds.dead_lettered_messages, aggregation = "Maximum" }
      Size                 = { threshold = var.alert_thresholds.size_bytes, aggregation = "Maximum" }
      ServerErrors         = { threshold = var.alert_thresholds.server_errors, aggregation = "Total" }
      ThrottledRequests    = { threshold = var.alert_thresholds.throttled_requests, aggregation = "Total" }
      NamespaceCpuUsage    = { threshold = var.alert_thresholds.cpu_percent, aggregation = "Maximum" }
      NamespaceMemoryUsage = { threshold = var.alert_thresholds.memory_percent, aggregation = "Maximum" }
    }""",
)


def test_service_bus_module_call_and_locals_are_unchanged():
    calls, local_values = module_calls_and_locals(MODULE)
    assert list(calls) == ["namespace"]
    assert calls["namespace"] == SERVICE_BUS_CALL
    assert local_values == SERVICE_BUS_LOCALS


def test_service_bus_module_writes_only_the_alerts():
    directory = TERRAFORM / MODULE
    assert not list(directory.glob("*override.tf*"))
    assert not list(directory.glob("*.tf.json"))
    resources = {}
    for path in directory.glob("*.tf"):
        for labels, parts in blocks_in(path):
            if labels[0] == "resource":
                resources[path.name, labels[1], labels[2]] = body(parts)
            if path.name != "main.tf":
                assert labels[0] not in ("module", "locals"), path.name
    assert list(resources) == [("main.tf", "azurerm_monitor_metric_alert", "this")]
    attributes, nested = resources["main.tf", "azurerm_monitor_metric_alert", "this"]
    assert attributes == expected(
        for_each="local.alerts",
        name='"alert-${var.name}-${lower(each.key)}"',
        resource_group_name="var.resource_group_name",
        scopes="[module.namespace.resource_id]",
        description='"SB-STD-009: ${each.key} on ${var.name}."',
        severity="2",
        frequency='"PT5M"',
        window_size='"PT15M"',
        tags="var.tags",
    )
    assert [labels for labels, _ in nested] == [("criteria",), ("action",)]


def test_service_bus_example_passes_every_module_input():
    assert_example_passes_every_input("service-bus", MODULE, {})
