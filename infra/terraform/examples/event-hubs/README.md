# Single-service Event Hubs root

Calls only the [Event Hubs module](../../modules/integration/event-hubs/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

Derived name: the private endpoint is `pep-<name>`.

**Changing `sku` to or from Premium replaces the namespace and deletes its
events.** [Read this first](../../modules/integration/event-hubs/README.md#changing-the-tier-can-delete-your-events).

## Defaults to check

Optional variables have the module's defaults. The
[module README](../../modules/integration/event-hubs/README.md#defaults-to-check)
gives the Microsoft sources. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `maximum_throughput_units` | Not set | Auto-inflate, Standard only. Read the [capacity warning](../../modules/integration/event-hubs/README.md#before-you-turn-on-auto-inflate) first |
| `trusted_service_access_enabled` | Off | Enable only with an approved exception |
| `lock` | CanNotDelete lock | EH-STD-009. `lock = null` removes it and needs an approved exception |
| `enable_telemetry` | Off | Azure Verified Module usage telemetry |

The root outputs `id` (the namespace ID), `name` and `event_hub_ids`.

This root creates no role assignments, diagnostic settings or alerts.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure.
