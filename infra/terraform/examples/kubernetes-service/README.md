# Single-service Kubernetes Service root

Calls only the [Kubernetes Service module](../../modules/containers/kubernetes-service/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

## Defaults to check

Optional variables have the module's defaults. The
[module README](../../modules/containers/kubernetes-service/README.md#defaults-to-check)
gives the Microsoft sources. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `availability_zones` | 1, 2, 3 | Use an empty list only in a region without zones |
| `sku_tier` | `Standard` | `Standard` or `Premium` |
| `defender_workspace_id` | None | Defender for Containers has a charge |
| `diagnostic_settings` | None | Supply a Log Analytics workspace. Logs have a charge; read [cost and categories](../../modules/containers/kubernetes-service/README.md#diagnostic-logs-and-cost) |
| `lock` | None | `{}` adds a CanNotDelete lock |
| `enable_telemetry` | Off | Azure Verified Module usage telemetry |

Some input changes cause an outage. Read
[these changes](../../modules/containers/kubernetes-service/README.md#changes-that-cause-an-outage)
before you apply to a running cluster.

The module has no maintenance window input. Set one outside this root.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure.
