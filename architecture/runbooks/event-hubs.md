---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Event Hubs operations and recovery runbook

Maturity: guidance. **No operational recovery step in this runbook has been tested.**
The [11 December Azure component test](../../infra/tests/azure/event-hubs/evidence-2026-12-11.md)
deployed and tore down a standalone namespace (no persistent environment remains
deployed). Rehearse this runbook outside production before relying on it.

## Scope

Consumer lag, throttling, regional failover and failback, and a deleted
namespace, for a namespace designed from the
[private Event Hubs pattern](../patterns/integration/private-event-hubs.md).
The pattern does not design geo-replication or geo-disaster recovery, so the
regional steps apply only if you have designed and set up one of them.

The [Terraform module](../../infra/terraform/modules/integration/event-hubs/main.tf)
manages the namespace and its system-assigned identity, event hubs, added
consumer groups and private endpoint. It creates a `CanNotDelete` lock by
default (EH-STD-009). It does not manage diagnostic settings (EH-STD-006), role
assignments, alerts (EH-STD-010, EH-STD-018, EH-STD-019), Capture, customer-managed keys or regional
recovery. No source check is recorded for this runbook. A change made in
the portal or CLI can differ from state. Plan before the next apply, and stop if
the plan replaces or destroys a namespace or event hub (EH-STD-011, see the
[policy page](../../infra/policy-as-code/EventHubs.md#requirement-controls)).
The lock can refuse `terraform destroy` with `ScopeLocked`, part way through
(seen in a test deployment). Do not rely on it to stop a destroy. Only that
policy check on a saved plan does. The reason for EH-STD-011 is a
repository position. No Microsoft page says whether deleted events can be
recovered. Event Hubs is [not a database, and Capture is the archive](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-features).

## Roles

Generic roles; no person or team is assigned.

| Role | Responsibility |
| --- | --- |
| Platform owner | Namespace capacity, configuration, promotion and failover |
| Workload owner | Clients, checkpoints, retries, idempotency and replay |
| Monitoring owner | Diagnostic setting, alerts and recipients |
| Network owner | Private endpoints, DNS and client paths in each region |
| Identity and security owner | Role assignments, keys and exceptions |
| Data owner | Accepts possible event loss and validates the result |
| Governance owner | Sets the tag values |
| Approver | Authorises capacity changes, promotion, failover and removal; adopter input |

## Prerequisites

- Inputs the adopting organisation supplies: RPO, RTO, alert thresholds,
  approvers, escalation path and communication channel.
- A record of the tier and the recovery option in use. They decide which steps
  apply.
- Azure permissions to read metrics and logs and to change the namespace.
- A diagnostic setting that sends resource logs to a workspace (EH-STD-006).
  [Resource logs are not collected until one exists](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs).
- [Azure Service Health alerts](https://learn.microsoft.com/azure/reliability/reliability-event-hubs).
  Microsoft does not automatically notify you of zone or region outages.
  No EH-STD requires this. It answers EH-MS-004.
- Alerts on throttling (EH-STD-018) and, on Premium and Dedicated, consumer lag
  (EH-STD-010, EH-STD-019), created from the signals below.

## Requirement checks

These checks come from the [Event Hubs resource standard](../standards/event-hubs.md). None has been run in Azure.
Record each result, or why the check does not apply.

| Check | Applies when | What to check, and who does it |
| --- | --- | --- |
| EH-STD-012 | An approved GR-001 exception opens a public path | Network owner: the network rules default action is `Deny`. |
| EH-STD-013 | An approved GR-001 exception opens a public path | Network owner: the rule set lists at least one IP or virtual network rule. |
| EH-STD-014 | Always | Network owner: a private DNS zone for Event Hubs, such as `privatelink.servicebus.windows.net`, is linked to the client virtual network, the endpoint has a DNS zone group, and the namespace name resolves to the private endpoint address from a client. |
| EH-STD-015 | Always | Identity and security owner: clients hold only Data Sender or Data Receiver, at event hub or consumer group scope. Applications do not hold Data Owner. |
| EH-STD-016 | Premium or Dedicated | Monitoring owner: the diagnostic setting includes `RuntimeAuditLogs`. |
| EH-STD-017 | Always | Platform owner: the private endpoint holds a non-blank value for each of the four tag keys. |
| EH-STD-018 | Always | Monitoring owner: a metric alert on `ThrottledRequests` uses your threshold and notifies an action group. |
| EH-STD-019 | Premium or Dedicated | Monitoring owner: a log alert fires when no `ConsumerLag` record arrives within your window. Record any consumer group that is idle by design. |
| EH-STD-020 | Standard | Monitoring owner: a dated record names the lag check that compensates, and its owner. |
| EH-STD-021 | A plan deletes or replaces an event hub | Data owner: approval is recorded before the apply. |
| EH-STD-022 | Always | Platform owner: `zoneRedundant` is `true`, or the reason is recorded. |
| EH-STD-023 | Data classification calls for a customer-managed key | Data owner: the key is set while the namespace is new or empty, or the reason for platform-managed keys is recorded. |
| EH-STD-024 | EH-STD-023 applies | Identity and security owner: the key vault has soft delete and purge protection on. |
| EH-STD-025 | Always | Workload owner: producers set no partition ID, and set a partition key only where order matters. |
| EH-STD-026 | Standard with auto-inflate | Platform owner: the maximum throughput units equal your chosen value. |
| EH-STD-027 | A regional recovery target, with geo-replication or geo-disaster recovery | Platform owner: a dated failover rehearsal inside your interval records the result and downtime. |
| EH-STD-028 | Geo-disaster recovery | Identity and security owner: each role assignment on the primary also exists on the secondary before failover. |
| EH-STD-029 | Geo-replication | Monitoring owner: an alert on `ReplicationLagDuration` uses your threshold. |
| EH-STD-030 | Always | Workload owner: no client project references `WindowsAzure.ServiceBus`. |
| EH-STD-031 | Blob Storage checkpoint store | Workload owner: each consumer group has its own container, used for nothing else. The account has hierarchical namespace, blob soft delete and versioning off. |
| EH-STD-032 | Events must be replayable beyond retention | Data owner: Capture is on, or a dated record accepts the loss and names who accepted it. |
| EH-STD-033 | A regional recovery target | Platform owner: geo-replication or geo-disaster recovery is in use. A dated record names which, and the accepted data loss. |
| EH-STD-034 | Data classification calls for a customer-managed key | Platform owner: the namespace is Premium or in a Dedicated cluster, or the reason for platform-managed keys is recorded. |

## Signals

Microsoft's
[monitoring page](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs)
gives example alerts, not thresholds for your workload. EH-STD-018 requires the
throttling alert. EH-STD-010 and EH-STD-019 require consumer lag alerts on
Premium and Dedicated. **Every threshold is your input.** Metric names come from the
[monitoring reference](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs-reference).

| Concern | Metric or log | Limit |
| --- | --- | --- |
| Throttling and quotas (EH-STD-018) | `ThrottledRequests`, `QuotaExceededErrors` | Split by `EntityName` and `OperationResult` |
| Errors | `ServerErrors`, `UserErrors` | `DiagnosticErrorLogs` gives messages |
| Traffic and capacity | `IncomingBytes`, `IncomingMessages`, `OutgoingBytes`, `OutgoingMessages`, `ActiveConnections`, `Size` | Compare with purchased capacity |
| Namespace load | `NamespaceCpuUsage`, `NamespaceMemoryUsage` | Premium |
| Consumer lag (EH-STD-010, EH-STD-019) | `ConsumerLag` in `ApplicationMetricsLogs` | Premium and Dedicated, as a log search alert. No tier has a lag metric. Standard has no signal |
| Replication | `ReplicationLagCount`, `ReplicationLagDuration` | Geo-replication |
| Capture | `CaptureBacklog` | Only with Capture |
| Authentication failures | No dedicated metric found | No EH-STD requires an alert (EH-MS-032). The Well-Architected guide names `RequestsAuthenticationError`, which the monitoring reference does not list. Do not alert on it. `UserErrors` split by `OperationResult` is an unverified substitute |

Do not use the deprecated upper-case metrics, such as `INMSGS`.

## Consumer lag

This section covers the lag alerts required by EH-STD-010 and EH-STD-019.

1. Measure it.
   - Premium and Dedicated: query `ConsumerLag` by consumer group and partition.
     For Kafka it is commit lag, and nothing is emitted if no group committed on
     that partition in the last hour. For AMQP it is delivery lag, which ignores
     checkpoints. **No records does not mean no lag**, so the log search alert
     must also fire when no records arrive. It needs a diagnostic setting to
     Log Analytics. Read on 2026-12-09 in the
     [monitoring data reference](https://learn.microsoft.com/en-us/azure/event-hubs/monitor-event-hubs-reference),
     not a recorded source check.
   - Basic and Standard: no tier has a lag metric and these tiers have no lag log
     category, so there is no platform signal. Having the consumer emit its own
     lag is our recommendation, not Microsoft guidance.
2. Check for throttling (next section). Egress throttling raises no exception,
   so compare outgoing volume with capacity.
3. Check consumer health, downstream failures and the checkpoint store.
4. Add consumer instances only up to the partition count.
   [Instances beyond it stay idle](https://learn.microsoft.com/azure/event-hubs/event-hubs-scalability).
5. Compare the oldest unprocessed event with the retention period, and tell the
   data owner if events could expire first. Changing retention
   [also applies to existing events](https://learn.microsoft.com/azure/event-hubs/event-hubs-features),
   so do not shorten it during an incident. If you lengthen it outside
   Terraform, set `message_retention_days` to match before the next apply.
   Otherwise the apply restores the old value, and events can expire.
6. Add partitions only on Premium or Dedicated, and only with approval. The
   count cannot be reduced, and
   [adding partitions changes how keys map to partitions](https://learn.microsoft.com/azure/event-hubs/dynamically-add-partitions).
   Restart event processor instances afterwards. Then raise `partition_count` in
   Terraform to match before the next apply. The count
   [can be increased but not decreased](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-scalability),
   and the
   [AzureRM 4.12.0 provider rejects a decrease](https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.12.0/internal/services/eventhub/eventhub_resource.go),
   so later applies fail until the code matches.
7. Expect reprocessing after a restart; processing must be idempotent.

## Throttling

This section covers the throttling alert required by EH-STD-018.

1. Check `ThrottledRequests` and `QuotaExceededErrors` by `EntityName` and
   `OperationResult`, and read `DiagnosticErrorLogs`.
2. Match the error.

   | Symptom | Action | Source |
   | --- | --- | --- |
   | `ServiceBusy` on send | Ingress is over capacity; throughput units are shared by the whole namespace | [Scalability](https://learn.microsoft.com/azure/event-hubs/event-hubs-scalability) |
   | Error 50002 | Check for a hot partition or too few throughput units; fix key distribution or add capacity | [Messaging exceptions](https://learn.microsoft.com/azure/event-hubs/event-hubs-messaging-exceptions) (legacy page) |
   | Error 50008 | Reduce `GetRuntimeInformation` calls | [Messaging exceptions](https://learn.microsoft.com/azure/event-hubs/event-hubs-messaging-exceptions) |
   | Error 50013 | Check application group throttling policies | [Monitoring reference](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs-reference) |
   | Quota exceeded reason | Check for too many active readers in a consumer group | [.NET exceptions](https://learn.microsoft.com/azure/event-hubs/exceptions-dotnet) |

3. Keep SDK retries on; do not add a tight retry loop around them.
4. Raise capacity with approval. [Auto-inflate is Standard only and does not
   scale down](https://learn.microsoft.com/azure/event-hubs/event-hubs-auto-inflate),
   so set a maximum and plan who reduces capacity afterwards. With the module,
   set `capacity` to match any auto-inflate growth before the next apply, or the
   apply can reduce it. The module caps `maximum_throughput_units` at 20.
   Premium capacity must be 1, 2, 4, 6, 8, 10, 12 or 16. **Do not change `sku`
   to or from Premium to add capacity: it replaces the namespace and deletes
   its events.** See
   [the module warning](../../infra/terraform/modules/integration/event-hubs/README.md#changing-the-tier-can-delete-your-events).
5. With asynchronous geo-replication, check replication lag. The primary
   throttles when lag exceeds the configured maximum. Microsoft's remedy is to
   [remove an unhealthy secondary](https://learn.microsoft.com/azure/event-hubs/geo-replication).
   **Warning: removing a secondary deletes its data and your regional
   protection until you add one again. Get approval from the data owner first.**

## Zone failure

EH-STD-022 covers zones. EH-STD-027 to EH-STD-029 and EH-STD-033 cover regional
recovery. See also EH-MS-004 and EH-MS-010 to EH-MS-012 in the resource
standard.

Basic, Standard and Premium namespaces are
[zone redundant automatically in supported regions](https://learn.microsoft.com/azure/reliability/reliability-event-hubs),
with no failover step. Expect possible short interruption, keep clients
retrying and verify send and receive. For Dedicated, you must
[request zone redundancy at cluster creation](https://learn.microsoft.com/azure/reliability/reliability-event-hubs#configure-availability-zone-support),
with at least three capacity units. It cannot be enabled on an existing
namespace that lacks it. Confirm that your namespace has it before you need it.

## Regional failover: geo-replication

Premium and Dedicated. Promotion is manual. Sources:
[geo-replication](https://learn.microsoft.com/azure/event-hubs/geo-replication)
and [using geo-replication](https://learn.microsoft.com/azure/event-hubs/use-geo-replication).

Before an incident, the secondary region needs its own private endpoint, DNS,
checkpoint store and compute. Use current SDKs: geo-replication changes the
AMQP checkpoint format, and a forced promotion before a new-format checkpoint
exists risks data loss.

**Secondary region outage with synchronous replication:**
[the primary cannot complete writes while any secondary region is
unavailable](https://learn.microsoft.com/en-us/azure/reliability/reliability-event-hubs).
Promotion is not the fix for this case. Microsoft's remedy is to remove the
unavailable secondary.
**Warning: removing a secondary deletes its data and your regional protection
until you add one again. Get approval from the data owner first.** Check that
sends succeed, and plan who adds the secondary again.

Steps to promote a secondary when the primary is affected:

1. Decide. Microsoft's example trigger is lost connectivity for longer than 15
   to 20 minutes; your trigger is your input.
2. Check replication lag and record it.
3. Choose the promotion type and get approval.
   - Planned: waits for the secondary to catch up, with no loss. It needs all
     regions available.
   - Forced: asynchronous replication can lose events.
     **Lost data cannot be recovered.**
4. In the portal, open the namespace, select **Geo-replication**, select the
   failover icon, choose planned or forced and type `promote`. A planned
   promotion can be switched to forced. We have not checked CLI or API steps.
5. Producers are rejected and consumers are unsupported until promotion
   completes. Microsoft pages disagree on duration (about 5 to 10 minutes, or
   under two minutes), so do not rely on either for RTO.
6. Verify DNS, private paths, send, receive and consumers resuming from the last
   committed offset. Expect duplicates.

**Failback:** run the same promotion towards the original region once it is
healthy and caught up.

## Regional failover: metadata geo-disaster recovery

Standard or higher. **It copies entities and settings, not events.** Failover is
manual and one way. Sources:
[geo-disaster recovery](https://learn.microsoft.com/azure/event-hubs/event-hubs-geo-dr)
and [configuring it](https://learn.microsoft.com/azure/event-hubs/configure-geo-disaster-recovery).

Before an incident, clients use the alias, and the secondary has capacity, role
assignments, private endpoints, DNS and any registered schemas. Pairing checks
that private endpoints exist, not that they work, so test them.

**Create every private endpoint on the primary before pairing.** While a pairing
exists,
[creating a private endpoint on the primary namespace fails](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-geo-dr).
This also affects a `terraform apply` that creates or replaces the primary's
private endpoint.

1. Confirm that events not yet consumed will not be on the secondary. Get
   approval from the data owner and approver.
2. Run the failover with one of these. The target namespace differs.
   - Portal: open the **primary** namespace, select **Geo-recovery**, then
     **Failover**
     ([configuration guide](https://learn.microsoft.com/azure/event-hubs/configure-geo-disaster-recovery)).
   - PowerShell: run `Set-AzEventHubGeoDRConfigurationFailOver` against the
     **secondary** namespace; `-Name` is the alias
     ([cmdlet example](https://learn.microsoft.com/powershell/module/az.eventhub/set-azeventhubgeodrconfigurationfailover)).
   - Azure CLI (`az eventhubs georecovery-alias fail-over`) and REST: give the
     **secondary** namespace. This is our inference: Microsoft's
     [CLI](https://learn.microsoft.com/cli/azure/eventhubs/georecovery-alias)
     and [REST](https://learn.microsoft.com/rest/api/eventhub/disaster-recovery-configs/fail-over)
     references do not say. Rehearse it before you rely on it.
3. The alias moves to the secondary and the pairing is removed. Microsoft pages
   disagree on duration (5 to 10 minutes, or nearly instantaneous).
4. Verify event hubs, consumer groups and settings. Recent changes may be
   missing.
5. Restart receivers with a new starting position: `FromStart`, `FromEnd` or
   `FromEnqueuedTime`. Old offsets cannot be reused.
6. Pair the new primary with another passive namespace to restore protection.
7. When the old primary returns, retrieve the events still on it, if the data
   owner needs them and they are within retention.

Breaking a pairing, for example after a configuration mistake, is a separate
action from failover.

**Failback: use a new, empty namespace.** Microsoft pages conflict.
[Reliability in Event Hubs](https://learn.microsoft.com/azure/reliability/reliability-event-hubs)
says to pair again with the recovered region as secondary, then fail over.
[The configuration guide](https://learn.microsoft.com/azure/event-hubs/configure-geo-disaster-recovery)
says only new namespaces can be added to a failover pairing, and that failing
back is not supported. Until Microsoft resolves this:

1. Create a new, empty namespace in the original region, with the same
   prerequisites as any secondary.
2. Pair it as the secondary of the current primary and wait for metadata to
   synchronise.
3. In an approved window, fail over to it and repeat the checks above. Events do
   not move, so drain consumers first.
4. Retiring the old namespace needs the lock lifted. That is a temporary manual
   action by the person named as who may lift it, not an EH-STD-009 exception.
   Restore the lock on any namespace you keep.

## Deleted namespace

**We found no soft delete, undelete or restore documentation for Event Hubs.**
That is a lack of documentation, not proof. Plan on rebuilding.

1. Open an Azure support case at once. For a deleted resource group, Microsoft
   says [deletion is irreversible and recovery is not always
   possible](https://learn.microsoft.com/azure/azure-resource-manager/management/delete-resource-group).
2. Assume events are lost and old checkpoints are invalid (our inference). Tell
   the data owner and workload owner.
3. Delete leftover
   [diagnostic settings](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings)
   before recreating, or they can apply to the new resource.
4. Recreate from infrastructure as code. Reusing the name in another
   subscription needs a
   [four-hour wait](https://learn.microsoft.com/azure/event-hubs/event-hubs-faq);
   timing for the same subscription is not documented.
5. Check that no SAS rules exist, because none are expected (EH-STD-004). Then
   check each item. This list is ours, not a Microsoft procedure: namespace
   settings, event hubs, partitions, retention, consumer groups, schemas,
   managed identity, role assignments, private endpoint and
   DNS, network rules, diagnostics, Capture, geo pairing and alerts. Create the
   private endpoint before any geo-disaster recovery pairing: creating one on a
   paired primary fails.
6. Reset consumer checkpoints, then test send, receive and expected denial.

Captured files remain only as far as the storage account kept them. We have not
checked a procedure to replay events from Capture.

To reduce the risk, the [Event Hubs resource standard](../standards/event-hubs.md)
requires a
[`CanNotDelete` lock](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources)
on the namespace (EH-STD-009). The module creates it by default. A plan with
`lock = null` fails the policy rule, and no recorded-exception route exists yet.
Removing or replacing a namespace needs the lock lifted. That is a temporary
manual action by the person named as who may lift it, not an EH-STD-009
exception. The lock refuses a delete by Azure CLI or portal and can also refuse
`terraform destroy` part way through with `ScopeLocked`. For an authorised
removal, have the named lock owner lift the lock out-of-band before running
`terraform destroy` (a plan with `lock = null` fails the EH-STD-009 policy rule).
It does not protect data operations, and it also blocks deleting role
assignments in its scope. This is general Azure Resource Manager behaviour. The
requirement is this repository's, not an Event Hubs recommendation from
Microsoft.

## Rollback

- Capacity: reduce it by hand when safe. Added partitions cannot be removed.
- Geo-replication: promote the original region again. Events lost by a forced
  promotion stay lost.
- Geo-disaster recovery and deletion: no rollback. Follow failback or rebuild.

## Not covered

Replay from Capture, Schema Registry recovery, Kafka client recovery, Dedicated
cluster operations, application group design and checkpoint store recovery.
These are gaps.

## Evidence to keep

Keep outside source control, with restricted access: approvals, times,
replication lag before promotion, promotion type, validation results, event
loss assessment and incident notes. Do not store credentials, identifiers or
addresses in this repository.
