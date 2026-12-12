# Single-service Kubernetes Service root

Calls the [Kubernetes Service module](../../modules/containers/kubernetes-service/README.md)
and, when you give it a workspace, the
[diagnostic-setting module](../../modules/management/diagnostic-setting/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

> **Warning: removing `log_analytics_workspace_id` later deletes the diagnostic
> setting this root made** (named `diag-<name>`). Logging stops. Rows already in
> the workspace stay until its retention ends. The root never changes the
> workspace.

Derived name: the diagnostic setting is `diag-<name>`. Outputs: `id`,
`private_fqdn` and `diagnostic_setting_name`.

## Defaults to check

Optional variables have the module's defaults. The
[module README](../../modules/containers/kubernetes-service/README.md#defaults-to-check)
gives the Microsoft sources. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `availability_zones` | 1, 2, 3 | Use an empty list only in a region without zones |
| `sku_tier` | `Standard` | `Standard` or `Premium` |
| `defender_workspace_id` | None | Defender for Containers has a charge |
| `log_analytics_workspace_id` | None | Set the workspace for production. It adds one `kube-audit-admin` setting to a resource-specific table (`AKSAuditAdmin`). Logs have a charge; read [cost and categories](../../modules/containers/kubernetes-service/README.md#diagnostic-logs-and-cost) |
| `diagnostic_settings` | None | The module's own input, with more categories. Leave it empty when you set `log_analytics_workspace_id`, which refuses both. Logs have a charge; read [cost and categories](../../modules/containers/kubernetes-service/README.md#diagnostic-logs-and-cost) |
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
