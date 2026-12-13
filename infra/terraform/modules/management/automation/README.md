# Private Automation account for hybrid workers

Provide one Basic Automation account for a single environment and privilege boundary.

## Overview

Deleting the account interrupts scheduling. Preserve reviewed runbooks, schedules and asset references separately. Rotate any credentials exposed in old job records.

The account requests a system-assigned identity and disables public and local access. Use only compatible hybrid jobs.
The profile creates no worker, webhook, job, runbook or role assignment. Exclude cloud execution, webhook triggers and source control auto-sync.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/automation_account.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/automation/disable-local-authentication) before upgrading.

## Prerequisites

Arrange private endpoint connectivity, DNS and extension-based Hybrid Runbook Workers. Check that each target accepts the intended identity.
Agree on worker patching, least privilege, log destinations, job concurrency and the maximum safe duration.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Automation account name, 6 to 32 lowercase letters, digits or internal hyphens. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/automation/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/automation/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Azure resource ID for the platform owner. |
| `name` | Resolved service name. |
| `sku_name` | Account pricing tier. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#management-automation-standard) against the [resource standard](../../../../../architecture/standards/automation.md).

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
