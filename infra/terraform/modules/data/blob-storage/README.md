# Blob storage module

Creates one Azure storage account for Blob storage, a private endpoint, a
CanNotDelete lock, a diagnostic setting for blob logs, a lifecycle rule that
deletes old blob versions, and Defender for Storage. The standard is
[`blob-storage.yaml`](../../../../../architecture/standards/blob-storage.yaml)
(BLOB-STD-001 to BLOB-STD-011).

The module uses `azurerm`, not the Azure Verified Module
[`Azure/avm-res-storage-storageaccount/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-storage-storageaccount/azurerm/0.11.0)
0.11.0. That module declares the account with `azapi_resource`, so a plan test
cannot read the account settings and the policy checks cannot match an
`azurerm_storage_account`. It also has no input for Defender for Storage.

## Changes that delete or replace

- **Changing `name`, `location` or `resource_group_name` replaces the storage
  account.** That deletes its data. Plan first and reject a plan that replaces
  `azurerm_storage_account.this`.
- **Changing `account_replication_type` between ZRS and GZRS** starts a live
  conversion in Azure, not a replacement. Check the
  [conversion limits](https://learn.microsoft.com/en-us/azure/storage/common/redundancy-migration)
  first.
- **The lock does not stop Terraform.** A CanNotDelete lock refuses a delete
  made with the Azure CLI or the portal. It can also stop `terraform destroy`
  part way with `ScopeLocked`. To remove an account on purpose, get approval,
  apply with `lock = null`, then destroy.

## Resources created

| Terraform resource type | Azure resource type | Tagged | When |
| --- | --- | --- | --- |
| `azurerm_storage_account` | `Microsoft.Storage/storageAccounts` | Yes | Always |
| `azurerm_private_endpoint` (with DNS zone group) | `Microsoft.Network/privateEndpoints` | Yes | Always |
| `azurerm_management_lock` | `Microsoft.Authorization/locks` | No tags | By default. Not when `lock = null` |
| `azurerm_monitor_diagnostic_setting` | `Microsoft.Insights/diagnosticSettings` | No tags | Always |
| `azurerm_storage_management_policy` | `Microsoft.Storage/storageAccounts/managementPolicies` | No tags | Always |
| `azurerm_security_center_storage_defender` | `Microsoft.Security/defenderForStorageSettings` | No tags | By default. Not when `defender_for_storage_enabled = false` |

## Defaults to check

| Setting | Default | Requirement |
| --- | --- | --- |
| Public network access | Off, not configurable. Firewall default action `Deny`, no trusted-services bypass | BLOB-STD-001 |
| Shared Key, anonymous access | Off, not configurable. Portal defaults to Entra ID | BLOB-STD-002 |
| Secure transfer, minimum TLS | On, TLS 1.2, not configurable | BLOB-STD-003 |
| Redundancy | ZRS. GZRS allowed. LRS rejected | BLOB-STD-004 |
| Blob and container soft delete | 7 days. Range 7 to 365 | BLOB-STD-005 |
| Lock | CanNotDelete | BLOB-STD-006 |
| Blob logs | StorageRead, StorageWrite, StorageDelete to your workspace | BLOB-STD-007 |
| Tags | Four required, non-blank | BLOB-STD-008 |
| Cross-tenant replication | Off, not configurable | BLOB-STD-009 |
| Versioning, lifecycle | On. Versions deleted 90 days after creation | BLOB-STD-010 |
| Defender for Storage | On | BLOB-STD-011 |

Exceptions the standard allows (a LRS account, a trusted-services bypass, no
lock, no Defender) are inputs only where listed: `trusted_service_access_enabled`,
`lock = null` and `defender_for_storage_enabled = false`. Each needs the
approval the standard names. LRS needs a change to this module.

## Why the diagnostic setting is in this module

BLOB-STD-007 needs a diagnostic setting on the blob service. A module must not
call the sibling `diagnostic-setting` module, and composing it in an example
root would leave the requirement unproved by this module's tests. This module
therefore writes `azurerm_monitor_diagnostic_setting` itself, to a Log Analytics
workspace you supply as `log_analytics_workspace_id`. The target is
`<account id>/blobServices/default`. Other destinations (storage account, event
hub) are not offered.

## Inputs and responsibilities

**You supply:** resource group, region, name, tags, subnet, private DNS zone
(`privatelink.blob.core.windows.net` in Azure public cloud) and workspace. The
private endpoint is created in `location`, so the subnet must be in that
region.

**Not created:** DNS zones, role assignments, containers, alerts, policy
assignments, malware scanning or sensitive data discovery settings. Shared Key
is off, so grant clients a narrow
[Blob data role](https://learn.microsoft.com/en-us/azure/storage/blobs/authorize-access-azure-active-directory)
yourself. The Terraform provider needs `storage_use_azuread = true` to manage
data plane settings.

**Outputs:** `id`, `name`, `blob_service_id`, `primary_blob_endpoint`.

## How each requirement is tested

Tests in `tests/baseline.tftest.hcl` are named for the requirement they prove
(`BLOB_STD_005_soft_delete_seven_days`). They use `command = apply` against
mock providers, so each assertion reads the planned resource. No Azure call is
made.

To run them: `terraform init -backend=false`, then `terraform test`. It worked
when every run passes.

The module has not been planned or deployed against Azure. The
[policy checks](../../../../policy-as-code/BlobStorage.md) are partial.
