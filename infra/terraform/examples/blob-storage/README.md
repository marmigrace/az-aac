# Single-service Blob storage root

Calls only the [Blob storage module](../../modules/data/blob-storage/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

> **Warning: changing `name`, `location` or the resource group replaces the
> storage account and deletes its data.** Read every plan before you apply.

Derived name: the private endpoint is `pep-<name>`. Outputs: `id`, `name` and
`blob_service_id`.

## Before you run it

These must already exist:

- a resource group;
- a subnet for the private endpoint, in the same region as `location`;
- the private DNS zone for blob storage
  (`privatelink.blob.core.windows.net` in Azure public cloud);
- a Log Analytics workspace for the blob logs.

The identity that runs Terraform needs a Blob data role as well, because Shared
Key is off.

## Defaults to check

Optional variables have the module's defaults. The
[module README](../../modules/data/blob-storage/README.md#defaults-to-check)
lists each one with its requirement. Decide each one for production.

| Variable | Default | Check |
| --- | --- | --- |
| `account_replication_type` | `ZRS` | `GZRS` for a regional recovery need |
| `soft_delete_retention_days` | 7 | 7 is the minimum the standard allows |
| `version_retention_days` | 90 | Old versions cost storage until deleted |
| `trusted_service_access_enabled` | Off | Enable only with an approved exception |
| `defender_for_storage_enabled` | On | Off only in non-production with accepted risk |
| `lock` | `CanNotDelete` | `null` needs an approved exception |

This root creates no containers, role assignments or alerts.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure. They worked when every run
passes. This root has not been applied in Azure.
