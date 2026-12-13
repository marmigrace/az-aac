# Service Bus module

Creates one Azure Service Bus Premium namespace with its queues, topics and
subscriptions, a private endpoint, role assignments, a diagnostic setting and
metric alerts. It uses the Azure Verified Module
[`Azure/avm-res-servicebus-namespace/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-servicebus-namespace/azurerm/0.5.0)
0.5.0 (Terraform 1.9+). The module is before version 1.0. This module writes
only the metric alerts itself, with `azurerm`.

This module has not been planned or deployed against Azure. Its tests use mock
providers.

The SB-STD-010 production lock check requires a resolved namespace ID and a matching CanNotDelete lock scope.
A new plan can leave these values unknown. The policy denies that plan until the binding can be verified.
A null lock is not proof of an approved exception.

## Read this before you change a plan

Check every plan before you apply it. A plan that replaces the namespace, a
queue, a topic or a subscription deletes the messages it holds. Messages
deleted this way cannot be recovered.

- Changing `name`, `location` or `resource_group_name` is expected to replace
  the namespace. Changing the name of a queue, topic or subscription is expected
  to replace it. The plan shows which, so read it.
- The CanNotDelete lock does not stop a replacement. Terraform removes the lock
  first when it replaces the namespace (inferred from the dependency, not
  tested). No policy check rejects such a plan yet.
- Premium is the only tier. There is no tier input, so the module cannot move a
  namespace to another tier.

## Resources created

| Terraform resource type | Azure resource type | Tagged | When |
| --- | --- | --- | --- |
| `azurerm_servicebus_namespace` (includes the network rule set) | `Microsoft.ServiceBus/namespaces` | Yes | Always |
| `azurerm_servicebus_queue` | `Microsoft.ServiceBus/namespaces/queues` | No tags | One per queue |
| `azurerm_servicebus_topic` | `Microsoft.ServiceBus/namespaces/topics` | No tags | One per topic |
| `azurerm_servicebus_subscription` | `Microsoft.ServiceBus/namespaces/topics/subscriptions` | No tags | One per subscription |
| `azurerm_private_endpoint` (includes the DNS zone group) | `Microsoft.Network/privateEndpoints` | Yes | Always |
| `azurerm_role_assignment` | `Microsoft.Authorization/roleAssignments` | No tags | One per role assignment you list |
| `azurerm_monitor_diagnostic_setting` | `Microsoft.Insights/diagnosticSettings` | No tags | Always |
| `azurerm_monitor_metric_alert` (written in this module) | `Microsoft.Insights/metricAlerts` | Yes | Seven, always |
| `azurerm_management_lock` | `Microsoft.Authorization/locks` | No tags | By default. Not when `lock = null` |

The Microsoft module also locks the private endpoint when the namespace is
locked. The Microsoft module uses `azapi` only for telemetry and for private
endpoint locks and role assignments, which this module does not use.

## Defaults to check

| Setting | Default | Basis |
| --- | --- | --- |
| Tier | Premium, not configurable | SB-STD-001. [Private endpoints need Premium](https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus) |
| Public network access | Off, not configurable | SB-STD-002. See [IP filtering](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-ip-filtering) |
| Network rule default action | `Allow`, not configurable | Has no effect while public network access is off. The Microsoft module rejects `Deny` with no rules |
| Trusted-services bypass | Off | SB-STD-002, a repository choice. Turn it on only with an approved exception |
| Private endpoint and private DNS zone | Always | SB-STD-003. See [Private Link](https://learn.microsoft.com/en-us/azure/service-bus-messaging/private-link-service) |
| Local (shared access signature) authentication | Off, not configurable | SB-STD-004. See [disable local authentication](https://learn.microsoft.com/en-us/azure/service-bus-messaging/disable-local-authentication) |
| Roles | Data Sender or Data Receiver only | SB-STD-005, namespace, queue or topic scope. Data Owner is rejected |
| Minimum TLS version | 1.2, not configurable | SB-STD-006. See [minimum TLS version](https://learn.microsoft.com/en-us/azure/service-bus-messaging/transport-layer-security-configure-minimum-version) |
| Logs | OperationalLogs and RuntimeAuditLogs to Log Analytics | SB-STD-008, and all metrics. The category choice is a repository choice |
| Alerts | Seven, to your action group | SB-STD-009. The thresholds are yours. A five minute check over a 15 minute window and severity 2 are repository choices |
| Lock | CanNotDelete | SB-STD-010. Leave `lock` out to keep it. `lock = null` removes it and needs an approved exception |
| Tags | Four required keys on the namespace, private endpoint and alerts | SB-STD-011 and GR-003 |
| Auto-delete on idle | Off, not configurable | SB-STD-012. Queues, topics and subscriptions never delete themselves |
| Telemetry | Off | The Microsoft module's own default is on |

## Inputs and responsibilities

**Derived names:** the private endpoint is `pep-<name>`. Each alert is
`alert-<name>-<metric>`.

**You supply:** resource group, region, name, tags, capacity (1, 2, 4, 8 or 16
messaging units), subnet, private DNS zone
(`privatelink.servicebus.windows.net` in Azure public cloud), Log Analytics
workspace, action group and the seven alert thresholds. The private endpoint is
created in `location`, so the subnet must be in that region. You also choose
queues, topics, subscriptions and role assignments.

**SB-STD-007 is yours to meet.** Pick a region with availability zones. The
module cannot check that. It plans the namespace in the region you give it.

**Not offered:** geo-replication (so no `ReplicationLagDuration` alert),
customer-managed keys, IP and virtual network rules, shared access policies,
subscription-scope roles, message forwarding, sessions and duplicate detection.
Add them only through a reviewed change to this module, because some change
SB-STD behaviour.

The module creates no DNS zones, action groups, workspaces or policy
assignments. Alerts read namespace-wide metrics. They do not split by queue or
topic.

**Outputs:** `id` (the namespace ID), `name`, `queue_ids`, `topic_ids`.

## The lock

A CanNotDelete lock refuses a delete made with the Azure CLI or the portal. It
can also refuse `terraform destroy` part way through, because child resources
inherit it. Do not rely on it to stop a destroy or a replacement.

To destroy a namespace on purpose:

1. Get the approvals for the removal.
2. Apply with `lock = null`. The lock is gone when `az lock list` no longer shows it.
3. Run `terraform destroy` with `lock = null`.

Only `CanNotDelete` is accepted. Check it worked: `terraform plan` lists
`azurerm_management_lock` for the namespace, and `az lock list` (after apply)
shows level `CanNotDelete`.

## How each requirement is tested

Tests in `tests/baseline.tftest.hcl` are named for the requirement they prove
(`SB_STD_004_local_authentication_off` for SB-STD-004). They run with
`command = apply` against mock providers, so each assertion reads the planned
namespace, private endpoint, lock, role assignments or diagnostic setting from
the Azure Verified Module's outputs. The alert tests read the planned alerts.
No Azure call is made.

| Requirement | What the test reads |
| --- | --- |
| SB-STD-001 | Namespace `sku` |
| SB-STD-002 | `public_network_access_enabled` on the namespace and its rule set, default action, and `trusted_services_allowed` |
| SB-STD-003 | Private endpoint count, subnet, DNS zone group and `namespace` sub-resource |
| SB-STD-004 | Namespace `local_auth_enabled` |
| SB-STD-005 | Role names on namespace and queue role assignments, and rejection of Data Owner |
| SB-STD-006 | Namespace `minimum_tls_version` |
| SB-STD-007 | Only that the namespace uses the region you supplied. Zone support is not tested |
| SB-STD-008 | Diagnostic setting workspace and log categories |
| SB-STD-009 | The seven alert metrics, their action group and your thresholds |
| SB-STD-010 | A CanNotDelete lock scoped to the namespace, and none when `lock = null` |
| SB-STD-011 | Tags on the namespace and the private endpoint |
| SB-STD-012 | `auto_delete_on_idle` on queues, topics and subscriptions. The mock stands in for Azure's own default |

To run them: `terraform init -backend=false`, then `terraform test`. It worked
when every run passes.

`scripts/tests/test_service_bus_module_settings.py` pins the arguments passed to
the Microsoft module. Update it only after a security review. The
[policy checks](../../../../policy-as-code/ServiceBus.md) for this module are
partial.
