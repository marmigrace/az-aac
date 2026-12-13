# DevTest Labs daily shutdown example

Schedule one daily shutdown for disposable virtual machines in an existing isolated lab.

## Overview

The schedule can interrupt work every day. Obtain agreement from every affected owner and move durable work outside the virtual machines first.

## Prerequisites

Use `subscription_id` and the required [module inputs](../../modules/compute/devtest-labs/README.md#prerequisites).
Confirm resource provider registration, cost approval and the [profile boundaries](../../../../architecture/pattern-catalogue.md#compute-devtestlabs-standard).
Use the [mock fixture](tests/baseline.tftest.hcl) to understand the input shape. Never deploy its synthetic values.

The lab owner confirms private subnets, shared public IP disabled, approved images, spending limits and disposable workloads only.
Record the current schedule. Confirm that lab policies and any per-machine overrides are compatible with the agreed shutdown time.
Use the existing lab name, resource group and region. Agree how users receive shutdown reminders outside this component.

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false -lockfile=readonly
```

## Usage

Run the offline tests below before requesting any live plan.
For a separately approved lab, use a fresh checkout and an existing private Azure Storage backend with Microsoft Entra authentication.
Supply `resource_group_name`, `storage_account_name`, `container_name` and a unique state `key` through a protected backend file.
Set `BACKEND_FILE`, `INPUT_FILE` and `PLAN_FILE` to absolute paths outside the repository. Use a short-lived identity.

```sh
terraform init -input=false -lockfile=readonly -backend-config="${BACKEND_FILE:?}"
terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"
```

Compare the proposed resources and [outputs](../../modules/compute/devtest-labs/README.md#usage) with the approved scope.
Stop on a replacement, deletion or unexpected charge. An apply requires a separate decision.

## Repository Structure

Review the [module call](main.tf), [variables](variables.tf), [outputs](outputs.tf), [backend](backend.tf) and [provider settings](providers.tf).

## Testing

```sh
terraform fmt -check -recursive
terraform validate
terraform test
```

Tests use a mock provider and plan only. Azure tests are **NOT RUN**.

After an authorised deployment, collect the following evidence.

Observe a disposable machine across the scheduled time, record its power and billing state, and confirm an alert for a missed stop.
Verify no unauthorised override can keep a machine running.

### Rollback

Restore the previously recorded schedule under a separate approval. Check the next execution and account for machines that remained on.

## Contributing

The project accepts [draft pull requests](../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../LICENSE).
