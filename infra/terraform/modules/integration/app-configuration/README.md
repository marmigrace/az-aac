# Private App Configuration store

Create one Standard store with purge protection and Microsoft Entra data access.

## Overview

Decide retention before creation. Changing it can replace the store. Purge protection can delay reuse of its name.
The example provider disables purge on removal and automatic recovery. Preserve these settings in any other calling root.

The store disables public access and local authentication. The management proxy uses pass-through authentication without private link delegation.
This profile creates no settings, feature flags, replicas, keys or role assignments. It uses service-managed encryption.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/app_configuration.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-private-endpoint) before upgrading.

## Prerequisites

Review the retention period and recovery objective before requesting a store. Keep independent exports of settings and labels.
The network owner supplies private endpoints and DNS. Give read-only clients the App Configuration Data Reader role at the agreed scope.
Keep secrets in Key Vault and migrate key-based clients before cutover.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Store name, 5 to 32 lowercase letters, digits or internal hyphens, starting with a letter. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `retention_days` | Approved soft-delete retention, 1 to 7 whole days. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/app-configuration/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/app-configuration/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Azure resource ID for the platform owner. |
| `name` | Resolved service name. |
| `soft_delete_retention_days` | Recovery window selected at creation. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#integration-appconfiguration-standard) against the [resource standard](../../../../../architecture/standards/app-configuration.md).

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
