# Managed Lustre scratch file system example

Build an 8 TiB zonal scratch file system without Blob integration or trusted client exclusions.

## Overview

**Replacement destroys local results. Keep authoritative input and job checkpoints outside the file system.**

Read the [resource standard](../../../../architecture/standards/managed-lustre.md). Use the [data module](../../modules/data/managed-lustre/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/managed_lustre_file_system) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

[Virtual network encryption](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/vnet-encryption) can still permit unencrypted traffic. Verify actual client connections before admitting sensitive data.
Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Confirm a dedicated subnet with adequate free addresses and a supported zone. Agree the Sunday maintenance window and cap job duration before allocating capacity.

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
| `subnet_id` | Use the dedicated file system subnet ID in this subscription. |
| `zone` | Choose a supported availability zone numbered 1, 2 or 3. |
| `maintenance_start_utc` | Use a Sunday maintenance start time in UTC, formatted HH:MM. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Verify that root maps to user and group 65534 on every client. Check denied mounts and encrypted transport. Stop if the service rejects an empty exclusion list.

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

Use platform-managed keys. The client owner must verify kernel support and end-to-end transport protection. The network owner supplies isolation. No Blob credentials, host mounts or checkpoint copy are managed here.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
