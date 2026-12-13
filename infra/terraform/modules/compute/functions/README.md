# Flex Consumption Python host

Provision a Linux FC1 plan and a Python 3.12 function host with managed storage access.

## Overview

Replacing the host can interrupt delivery or replay events. Preserve checkpoints and the previous package before changing storage or the plan.

The host uses 2,048 MB per instance and an explicit scale limit. The same identity handles host storage and the deployment container.
The profile builds the standard public Azure storage hostname for private DNS resolution. Custom endpoint suffixes need a different profile.
Public web access and basic publishing are disabled. The app and deployment site require at least TLS 1.2.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/function_app_flex_consumption.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-how-to) before upgrading.

## Prerequisites

Reserve an integration subnet delegated to `Microsoft.App/environments` and separate private endpoints for app and storage traffic.
Supply an existing user-assigned identity with the approved host and package permissions. Verify the dedicated storage account and container before creating the app.
Check regional Flex availability, network capacity, extension support and the downstream service limits. This example installs no code, triggers or bindings.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `plan_name` | Name for a new Linux plan, 3 to 32 lowercase letters, digits or internal hyphens. |
| `subnet_id` | Existing integration subnet resource ID. |
| `identity_id` | Resource ID of the existing user-assigned managed identity. |
| `storage_account_name` | Existing host and package storage account in public Azure, 3 to 24 lowercase letters or digits. |
| `container_name` | Existing package container, 3 to 63 lowercase letters, digits or single internal hyphens. |
| `maximum_instances` | Whole number of Flex instances, 40 to 1000 subject to the regional quota. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/functions/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/functions/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Azure resource ID for the platform owner. |
| `name` | Resolved service name. |
| `plan_id` | Flex Consumption plan ID. |
| `maximum_instance_count` | Configured scale limit. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#compute-functions-standard) against the [resource standard](../../../../../architecture/standards/functions.md).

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
