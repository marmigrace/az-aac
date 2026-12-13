# Private Batch account

Create a Batch account for service-managed pool allocation and Microsoft Entra access.

## Overview

Removing the account can interrupt jobs and lose unfinished work. Copy inputs, outputs and checkpoints to independent storage first.

The account uses `BatchService` allocation and a system-assigned identity. Only the `AAD` authentication mode is requested.
No pools, tasks or job credentials are created. Clients that need task tokens or shared keys cannot use this profile.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/batch_account.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/batch/account-key-rotation) before upgrading.

## Prerequisites

Obtain regional account quota. Reserve private endpoint paths for both `batchAccount` and `nodeManagement`.
The pool owner provides simplified node communication, private nodes, explicit outbound access and a separate identity for task data.
Agree maximum node counts, image support, storage durability and a job deadline before creating pools.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Batch account name, 3 to 24 lowercase letters or digits. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/batch/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/batch/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Azure resource ID for the platform owner. |
| `name` | Resolved service name. |
| `pool_allocation_mode` | Pool allocation mode for capacity planning. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#compute-batch-standard) against the [resource standard](../../../../../architecture/standards/batch.md).

## Testing

```sh
terraform fmt -check -recursive
terraform validate
terraform test
```

Tests use a mock provider and plan only. Azure tests are **NOT RUN**.
The [test cases](tests/requirements.tftest.hcl) exercise planned settings, input boundaries and invalid configurations.

## Contributing

The project accepts [draft pull requests](../../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../../LICENSE).
