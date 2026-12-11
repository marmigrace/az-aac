# Single-service Service Bus root

Calls only the [Service Bus module](../../modules/integration/service-bus/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

**A plan that replaces the namespace, a queue, a topic or a subscription deletes
its messages.**
[Read this first](../../modules/integration/service-bus/README.md#read-this-before-you-change-a-plan).

## Defaults to check

Optional variables have the module's defaults. The
[module README](../../modules/integration/service-bus/README.md#defaults-to-check)
gives the sources. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `queues`, `topics`, `role_assignments` | Empty | Roles are Data Sender or Data Receiver only |
| `trusted_service_access_enabled` | Off | Enable only with an approved exception |
| `lock` | CanNotDelete lock | SB-STD-010. `lock = null` removes it and needs an approved exception |
| `enable_telemetry` | Off | Azure Verified Module usage telemetry |

You also supply `diagnostic_workspace_id`, `action_group_id` and
`alert_thresholds`. Alert thresholds are yours to choose from your own load.
The region must have availability zones (SB-STD-007).

The root outputs `id` (the namespace ID), `name`, `queue_ids` and `topic_ids`.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure. They worked when every run
passes.
