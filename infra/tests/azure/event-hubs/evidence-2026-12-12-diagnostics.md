# Event Hubs diagnostics: not wired, 12 December 2026

Issue #118. The Event Hubs kit has no diagnostics step, and the example root does
not call the diagnostic-setting module. No Azure run was made for this kit.

## Result

`BLOCKED`. The kit cannot produce a `RuntimeAuditLogs` row, for two reasons.

1. **The category needs a more expensive tier.** Microsoft Learn says runtime
   audit logs are "available only in premium and dedicated tiers"
   ([Monitor Azure Event Hubs](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs)).
   The kit builds a Standard namespace with one throughput unit
   ([event-hubs.tfvars.json](event-hubs.tfvars.json)). EH-STD-008's tier rule
   asks for Standard or higher, and the kit uses the lowest. Changing it to Premium would raise the cost of every run
   and change what the kit proves for the other requirements.
2. **The category records data-plane work only.** The category logs "all data
   plane access operations (such as send or receive events)". Learn's example is to
   publish and consume events with an AMQP or Kafka client. The namespace is
   private, the kit makes no role assignment, and nothing in the test network can
   send or receive. This is the same problem as the Key Vault kit's data-plane
   call, and the kit has no honest event to make.

No workaround was added. Turning public access on, adding a role assignment or a
client to the kit, or using Premium would each weaken what the kit proves.

## What was checked

Read on 12 December 2026.

| Claim | Source |
| --- | --- |
| `RuntimeAuditLogs` is a category of `Microsoft.EventHub/namespaces`, with `Costs to export: Yes` | [Supported logs for Microsoft.EventHub/Namespaces](https://learn.microsoft.com/azure/azure-monitor/reference/supported-logs/microsoft-eventhub-namespaces-logs) |
| Its tables are `AzureDiagnostics` (Azure diagnostics mode) or `AZMSRunTimeAuditLogs` (resource-specific mode) | [AZMSRunTimeAuditLogs](https://learn.microsoft.com/azure/azure-monitor/reference/tables/azmsruntimeauditlogs) |
| Runtime audit logs are premium and dedicated only | [Monitor Azure Event Hubs](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs) |
| The category captures aggregated send and receive operations | [Azure Event Hubs monitoring data reference](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs-reference) |

## What would unblock it

Both of these, decided by the repository owner:

- A kit variant on Premium, with a client inside the test network that sends and
  receives one event. That needs a role assignment for the client and a cost
  limit for a Premium namespace.
- Or a different category. `OperationalLogs` records management operations and is
  listed for Standard, but it was not tested, and it is not the category the issue
  names.

Nothing here changes `as-built.yaml`: EH-STD-006 still says the kit deploys no log
destination.
