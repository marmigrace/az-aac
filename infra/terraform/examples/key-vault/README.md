# Single-service Key Vault root

Calls only the [Key Vault module](../../modules/security/key-vault/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

> **Warning: purge protection is on by default and cannot be turned off once
> enabled.** A deleted vault keeps its name until retention ends. For a
> throwaway test, set `purge_protection = false` before the first apply.

Derived name: the private endpoint is `pep-<name>`. Outputs: `id`, `name` and
`uri`.

## Before you run it

These must already exist:

- a resource group;
- a subnet for the private endpoint, in the same region as `location`;
- the private DNS zone for Key Vault
  (`privatelink.vaultcore.azure.net` in Azure public cloud).

You also need your tenant ID.

## Defaults to check

Optional variables have the module's defaults. The
[module README](../../modules/security/key-vault/README.md#defaults-to-check)
gives the Microsoft sources. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `sku_name` | `standard` | `premium` for HSM-protected keys |
| `soft_delete_retention_days` | 90 | Cannot be changed after creation |
| `purge_protection` | On | Irreversible |
| `trusted_service_access_enabled` | Off | Enable only with an approved exception |
| `diagnostic_settings` | None | Set an audit log destination for production |
| `lock` | None | `{}` adds a CanNotDelete lock |
| `enable_telemetry` | Off | Azure Verified Module usage telemetry |

This root creates no role assignments, secrets, keys, certificates or alerts.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure. They worked when every run
passes. The [Azure test](../../../tests/azure/key-vault/README.md) builds this
root in a test subscription. It has not been run.
