# Single-service Log Analytics workspace root

Calls only the
[Log Analytics workspace module](../../modules/management/log-analytics-workspace/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

> **Warning: some changes lose data.** Changing `name` or `location` replaces the
> workspace, and the new one is empty. Shortening retention can remove data for
> good. Read the
> [module README](../../modules/management/log-analytics-workspace/README.md#changes-that-lose-data)
> before you change a workspace that holds logs.

Outputs: `id`, `name` and `workspace_id`. Pass `id` as the
`workspace_resource_id` of another root's `diagnostic_settings`.

## Before you run it

These must already exist:

- a resource group, in the subscription you name;
- your values for retention and the four required tags (`cost_centre`, `owner`,
  `environment` and `data_classification`).

The network owner creates the Azure Monitor private link scope, private endpoint
and private DNS zones. This root creates none of them. With public access off
(the default), nothing can reach the workspace until the scope lists it.

## Defaults to check

Optional variables have the module's defaults. The
[module README](../../modules/management/log-analytics-workspace/README.md#defaults-to-check)
gives the reasons. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `public_network_access_for_query_enabled` | `false` | `true` only with an approved exception |
| `public_network_access_for_ingestion_enabled` | `false` | Check every sender has a private path first |
| `local_authentication_enabled` | `false` | Senders that need a shared key stop working |
| `resource_only_permissions_allowed` | `false` | Requires workspace permissions |
| `daily_quota_gb` | No cap | A cap stops collection of security data too |
| `tables` | None | Per-table plan and retention |
| `diagnostic_settings` | None | Set the audit log destination for production |
| `lock` | `CanNotDelete` | `null` only for a throwaway test workspace |
| `application_insights` | None | Optional workspace-based component |

This root creates no role assignments, alerts, budgets or policy assignments.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure. They worked when every run
passes. The [Azure test kit](../../../tests/azure/log-analytics-workspace/README.md)
passed for this root on 11 December 2026
([evidence](../../../tests/azure/log-analytics-workspace/evidence-2026-12-11.md)),
though the module changed on 13 December 2026 (`check_stale_proof.py`) and has
not been re-run since.
