# Single-service PostgreSQL root

Calls only the [PostgreSQL module](../../modules/data/postgresql-flexible-server/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

Derived name: the private endpoint is `pep-<name>`.

## Defaults to check

Optional variables have the module's defaults. The
[module README](../../modules/data/postgresql-flexible-server/README.md#defaults-to-check)
gives the Microsoft sources. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `maintenance_window` | Not set | Azure chooses the time. Microsoft says to use a custom window for production |
| `high_availability_mode` | `ZoneRedundant` | Has a cost |
| `backup_retention_days` | 7 | 7 to 35 |
| `geo_redundant_backup_enabled` | Off | Can only be set when the server is created |
| `storage_autogrow_enabled` | Off (Azure default) | A full server goes read-only. Use autogrow or a storage alert. Read the [replacement warning](../../modules/data/postgresql-flexible-server/README.md#before-you-turn-on-storage-autogrow) first |
| `ssl_min_protocol_version` | `TLSv1.2` (Azure default) | `TLSv1.3` is recommended if all clients support it. Encrypted connections are always required |
| `diagnostic_settings` | None | Supply a Log Analytics workspace |
| `log_analytics_workspace_id` | None | Sends `PostgreSQLLogs` to a resource-specific table (`PGSQLServerLogs`). Do not also set `diagnostic_settings` |
| `lock` | None | `{}` adds a CanNotDelete lock |
| `enable_telemetry` | Off | Azure Verified Module usage telemetry |

This root creates no alerts.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure.
