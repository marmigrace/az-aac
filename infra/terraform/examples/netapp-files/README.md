# NetApp Files capacity pool example

Create one NetApp account and an empty Premium capacity pool.

## Overview

**Capacity incurs charges before volumes exist. Never retire the pool while volumes or recovery copies depend on it.**

Read the [resource standard](../../../../architecture/standards/netapp-files.md). Use the [data module](../../modules/data/netapp-files/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/netapp_account) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Include capacity for a [restore to a new volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-restore-new-volume) when sizing the pool.
Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Confirm subscription capacity quota and regional availability. Size from a representative workload. Obtain separate approval for the volume network, protocol and recovery path.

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
| `pool_name` | Use a separate pool name of 3 to 24 lower-case letters or digits. Start with a letter. |
| `pool_size_tib` | Select a whole Premium pool capacity between 4 and 2048 TiB. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Check the pool tier, allocated size and automatic quality of service before provisioning any volume. Prove recovery to a separate volume before adoption.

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

No volume, export, network rule, Kerberos setup or directory credentials are created. The file owner must prove encrypted mounts and restricted clients in a separate volume design.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
