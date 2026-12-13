# Private Automation account for hybrid workers example

Provide one Basic Automation account for a single environment and privilege boundary.

## Overview

Deleting the account interrupts scheduling. Preserve reviewed runbooks, schedules and asset references separately. Rotate any credentials exposed in old job records.

## Prerequisites

Use `subscription_id` and the required [module inputs](../../modules/management/automation/README.md#prerequisites).
Confirm resource provider registration, cost approval and the [profile boundaries](../../../../architecture/pattern-catalogue.md#management-automation-standard).
Use the [mock fixture](tests/baseline.tftest.hcl) to understand the input shape. Never deploy its synthetic values.

Arrange private endpoint connectivity, DNS and extension-based Hybrid Runbook Workers. Check that each target accepts the intended identity.
Agree on worker patching, least privilege, log destinations, job concurrency and the maximum safe duration.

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

Compare the proposed resources and [outputs](../../modules/management/automation/README.md#usage) with the approved scope.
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

Run a harmless private job twice. Confirm the same final result and a denial outside the target scope.
Disconnect a worker under approval, verify another worker takes the next job and check the missed-job alert. Review logs for sensitive fields.

### Rollback

Disable scheduling before restoring a previous runbook. Reconcile completed actions before replaying any missed jobs.

## Contributing

The project accepts [draft pull requests](../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../LICENSE).
