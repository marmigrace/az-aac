# DevTest Labs daily shutdown

Schedule one daily shutdown for disposable virtual machines in an existing isolated lab.

## Overview

The schedule can interrupt work every day. Obtain agreement from every affected owner and move durable work outside the virtual machines first.

This component requests the enabled `LabVmsShutdown` schedule in UTC. It sends no notification or webhook.
It creates no lab, network, policy or virtual machine. An existing schedule requires a separate ownership and import decision. Do not overwrite it.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/dev_test_schedule.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/devtest-labs/devtest-lab-set-lab-policy) before upgrading.

## Prerequisites

The lab owner confirms private subnets, shared public IP disabled, approved images, spending limits and disposable workloads only.
Record the current schedule. Confirm that lab policies and any per-machine overrides are compatible with the agreed shutdown time.
Use the existing lab name, resource group and region. Agree how users receive shutdown reminders outside this component.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Existing lab name using the profile naming rule of 3 to 32 lowercase letters, digits or internal hyphens. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `shutdown_utc` | 24-hour UTC time as HHMM, from 0000 to 2359. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/devtest-labs/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/devtest-labs/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Azure resource ID for the platform owner. |
| `lab_name` | Existing lab affected by this schedule. |
| `shutdown_utc` | Planned shutdown time in UTC. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#compute-devtestlabs-standard) against the [resource standard](../../../../../architecture/standards/devtest-labs.md).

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
