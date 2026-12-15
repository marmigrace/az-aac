# Single-service Key Vault root

Calls the [Key Vault module](../../modules/security/key-vault/README.md) and,
when you give it a workspace, the
[diagnostic-setting module](../../modules/management/diagnostic-setting/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

> **Warning: purge protection is on by default and cannot be turned off once
> enabled.** A deleted vault keeps its name until retention ends. For a
> throwaway test, set `purge_protection = false` before the first apply.
>
> **Warning: removing `log_analytics_workspace_id` later deletes the diagnostic
> setting this root made** (named `diag-<name>`). Logging stops. Rows already in
> the workspace stay until its retention ends. The root never changes the
> workspace.

Derived names: the private endpoint is `pep-<name>` and the diagnostic setting
is `diag-<name>`. Outputs: `id`, `name`, `uri` and `diagnostic_setting_name`.

## Before you run it

These must already exist:

- a resource group;
- a subnet for the private endpoint, in the same region as `location`;
- the private DNS zone for Key Vault
  (`privatelink.vaultcore.azure.net` in Azure public cloud).

You also need your tenant ID.

## Defaults to check

Optional variables have the module's defaults, except `lock`, which defaults to
`CanNotDelete` here. The
[module README](../../modules/security/key-vault/README.md#defaults-to-check)
gives the Microsoft sources. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `sku_name` | `standard` | `premium` for HSM-protected keys |
| `soft_delete_retention_days` | 90 | Cannot be changed after creation |
| `purge_protection` | On | Irreversible |
| `trusted_service_access_enabled` | Off | Enable only with an approved exception |
| `log_analytics_workspace_id` | None | Set the workspace for production. It adds one `AuditEvent` setting to resource-specific tables (`AZKVAuditLogs`) |
| `diagnostic_settings` | None | The vault module's own input. It cannot set resource-specific tables. Leave it empty when you set `log_analytics_workspace_id`, which refuses both |
| `lock` | CanNotDelete | Check the vault parent and lock level before release. Only set null for an authorised removal. |
| `enable_telemetry` | Off | Azure Verified Module usage telemetry |

This root creates no role assignments, secrets, keys, certificates or alerts.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure. They worked when every run
passes. The [Azure test](../../../tests/azure/key-vault/README.md) builds this
root in a test subscription and checks that audit rows reach a workspace. See its
[diagnostics evidence](../../../tests/azure/key-vault/evidence-2026-12-11-diagnostics.md).
