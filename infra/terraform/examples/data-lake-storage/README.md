# Hierarchical lake storage example

Create a new hierarchical storage account with separate Blob and Data Lake endpoints.

## Overview

**The namespace choice is permanent. Soft delete cannot replace independent recovery of overwrites and permissions.**

Read the [resource standard](../../../../architecture/standards/data-lake-storage.md). Use the [data module](../../modules/data/data-lake-storage/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_account) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Do not treat a [hierarchical namespace upgrade](https://learn.microsoft.com/en-us/azure/storage/blobs/upgrade-to-data-lake-storage-gen2) as reversible when evaluating existing accounts.
Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Stop until the owner resolves BLOB-STD-010 and accepts the recovery test. Check both references privately. Supply network links, join rights, diagnostic access and separate lock authority.

## Install

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

Use the example only from an authorised checkout. Provide `subscription_id` and all [service inputs](variables.tf) through private deployment settings.
Configure a separate state key with Microsoft Entra authentication and scoped blob permissions.
The protected backend file supplies the storage account, container and key.

```sh
terraform init -input=false -backend-config="$BACKEND_FILE"
```

| Input | Contract |
| --- | --- |
| `name` | Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter. |
| `resource_group_name` | Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens. |
| `location` | Supply an approved Azure region code in lower case. |
| `tags` | Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case. |
| `private_endpoint_subnet_id` | Give the existing endpoint subnet ID in this subscription. |
| `blob_zone_id` | Supply the existing privatelink.blob.core.windows.net DNS zone ID. |
| `dfs_zone_id` | Supply the existing privatelink.dfs.core.windows.net DNS zone ID. |
| `log_analytics_workspace_id` | Supply a Log Analytics workspace resource ID for storage logs. |
| `recovery_decision_ref` | Give a BLOB-STD-010 decision reference of 4 to 64 letters, digits, dots, dashes or underscores. |
| `recovery_test_ref` | Give a recovery test reference of 4 to 64 letters, digits, dots, dashes or underscores. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Prove both normal service names resolve privately. Verify read, write and deletion logs. Test effective directory grants and restore an overwritten file with its permissions.

## Repository Structure

See the [configuration](main.tf), [inputs](variables.tf) and [mock plans](tests/baseline.tftest.hcl).

## Testing

```sh
terraform test
```

Run the mock plans in both directories. Keep synthetic values out of live deployments.
Azure tests have not run. Verify privileges, cost, recovery and cleanup with the owner before approval.

## Contributing

Open a draft pull request linked to an issue. Review changes to defaults and replacement behaviour before upgrading the provider.

## Security

The account has no containers or grants. Verify Defender and independent recovery externally. An identifier alone cannot grant approval. Use Microsoft Entra sign-in. Verify the deployment identity lacks `Microsoft.Storage/storageAccounts/listKeys/action`, including through inherited roles. AzureRM can store access keys in state if this permission is present, even with shared key access disabled. The lock protects management deletion only.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
