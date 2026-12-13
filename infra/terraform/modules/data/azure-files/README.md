# Private Azure Files module

Create a classic Azure Files share for domain-joined Windows clients.

## Overview

**Deleting the account can remove every local recovery point.** Changing the share name or protocol replaces the share.
Test an independently protected copy before accepting data. Share soft delete cannot restore overwritten files.

Use one Standard StorageV2 account and one transaction-optimised SMB share. Client access requires Kerberos and encrypted SMB 3.1.1.
The [verified account module 0.11.0](https://github.com/Azure/terraform-azurerm-avm-res-storage-storageaccount/blob/v0.11.0/main.tf)
uses AzAPI. Direct [AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_account)
lets the existing account checks inspect the planned resource.
The [share implementation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/storage/storage_share_resource.go)
uses Resource Manager when given `storage_account_id`. Do not switch to the deprecated name-based path.
The [share page](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_share) still warns about Shared Key. Confirm the ID path in the target before adoption.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 provider.
Read the [pattern](../../../../../architecture/patterns/data/files-standard.md) and the [standard](../../../../../architecture/standards/azure-files.md).
Use an existing Microsoft Entra Domain Services managed domain, suitable directory rights, AES-256 tickets and zone-redundant storage support.
Prepare private DNS links, client routes and TCP 445. Test the effective SMB encryption rule, including any explicit override.
Confirm an administrator can initialise file permissions without an account key.
Use the example provider features to avoid unrelated queue and static website reads.

## Install

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/azure-files/README.md). Check this module separately.

```sh
terraform validate
```

| Input | Contract |
| --- | --- |
| `resource_group_name`, `location` | Existing group and approved Azure public cloud region code |
| `log_analytics_workspace_id` | Existing workspace resource ID with agreed retention |
| `name`, `share_name` | Unique lower-case account and share names |
| `private_endpoint_name`, `private_endpoint_subnet_id`, `private_dns_zone_id` | File endpoint and the linked `privatelink.file.core.windows.net` zone |
| `quota_gib`, `share_delete_retention_days` | Whole 1 to 5,120 GiB and 7 to 365 days. Retention defaults to 7 |
| `tags` | Tag both account and endpoint. Attribute the share to its account |

Use `storage_account_id`, `share_id` and `private_endpoint_id` for read-back.
Compare `protocol` and `quota_gib` with the approved profile. Mount `unc_path` through the normal account hostname.
No role assignment, directory permission, independent copy, backup vault, Defender plan or alert is provisioned.

Supply non-blank `cost_centre`, `owner`, `environment` and `data_classification` values. Verify the approved vocabulary separately.

## Repository Structure

[Resources](main.tf), [inputs](variables.tf), [outputs](outputs.tf) and [mock tests](tests/baseline.tftest.hcl) define this contract.

## Testing

```sh
terraform fmt -check -recursive
terraform test
```

Use only the supplied plan tests with the mock provider. Run them in both directories.
A pass cannot establish live connectivity, effective access, recovery or cost.

## Contributing

Open a draft pull request linked to the implementation issue. A second reviewer checks the standard before merge.

## Security

Recheck the Resource Manager path, data plane feature, SMB settings and lock order when upgrading.
The provider documentation asks for an IP or subnet list. The schema permits empty lists.
Confirm both lists remain empty after deployment. Reject any unexpected allow rule.
The account lock blocks management deletions. It cannot stop an SMB overwrite.
Existing Blob checks partially cover GR-001, GR-002 and GR-003 on the account.
Review the file endpoint separately. Never use account-level TLS as proof of an encrypted mount.
Restrict state access. The provider can read keys if granted permission.

## Licence

See the [repository licence](../../../../../LICENSE).
