# DevTest Labs private Linux VM and daily shutdown

Keep the existing schedule-only profile or create one lab with a disposable Linux VM.

## Overview

The schedule can interrupt work every day. Obtain agreement from every affected owner and move durable work outside the virtual machines first.

This component requests the enabled `LabVmsShutdown` schedule in UTC. It sends no notification or webhook.
An existing schedule requires a separate ownership and import decision. Do not overwrite it.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/dev_test_schedule.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/devtest-labs/devtest-lab-set-lab-policy) before upgrading.

## New lab option

**Removing `new_lab` from a managed lab plans deletion of the lab and VM.**
Export valuable work first. Never switch an existing lab into this profile in place.

Use [the new lab fixture](tests/new_lab.tftest.hcl) for the input shape.
Supply a verified RSA public key, a pinned Linux gallery image and a size and total count within budget.
The fixture uses unusable synthetic key material. Validate the key outside Terraform.
Use a separate state and a fresh lab name. Leave `new_lab` null to manage only the schedule.

| Requirement | Configuration | Owner checks before use |
| --- | --- | --- |
| DTL-STD-001 and DTL-STD-002 | Deny public IPs on the managed lab subnet and VM. Request no shared ports or inbound NAT rules. | Verify every service-created network, including default networks, shared IPs, effective isolation and private administration. Block user access until verified. |
| DTL-STD-008 | Pin the VM image version. | Confirm image provenance. Enforce catalogue and artefact restrictions separately. |
| DTL-STD-010 and DTL-STD-011 | Request one allowed size, a total VM cap, one VM per user and daily shutdown. | Verify policy activation, shutdown overrides and remaining storage costs. Stop if default objects need import before creation. |

The module leaves private management access, network security groups, role assignments, encryption checks, alerts and endpoint protection to the owners. The managed network alone cannot establish isolation. No service-wide private access claim or Azure evidence exists.

## Prerequisites

The lab owner confirms private subnets, shared public IP disabled, approved images, spending limits and disposable workloads only.
Record the current schedule. Confirm that lab policies and any per-machine overrides are compatible with the agreed shutdown time.
For schedule-only use, supply the existing lab name, resource group and region. Agree how users receive shutdown reminders outside this component.

Only `new_lab` is optional. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Lab name using the profile naming rule of 3 to 32 lowercase letters, digits or internal hyphens. |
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
| `managed_lab` | Lab, network and VM IDs, configured size, count limit and public IP denial. Null in schedule-only mode. |
| `id` | Azure resource ID for the platform owner. |
| `lab_name` | Lab affected by this schedule. |
| `shutdown_utc` | Planned shutdown time in UTC. |

## Repository Structure

Review the [schedule](main.tf), [new lab](lab.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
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
