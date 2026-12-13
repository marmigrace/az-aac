# Flex Consumption Python host example

Provision a Linux FC1 plan and a Python 3.12 function host with managed storage access.

## Overview

Replacing the host can interrupt delivery or replay events. Preserve checkpoints and the previous package before changing storage or the plan.

## Prerequisites

Use `subscription_id` and the required [module inputs](../../modules/compute/functions/README.md#prerequisites).
Confirm resource provider registration, cost approval and the [profile boundaries](../../../../architecture/pattern-catalogue.md#compute-functions-standard).
Use the [mock fixture](tests/baseline.tftest.hcl) to understand the input shape. Never deploy its synthetic values.

Reserve an integration subnet delegated to `Microsoft.App/environments` and separate private endpoints for app and storage traffic.
Supply an existing user-assigned identity with the approved host and package permissions. Verify the dedicated storage account and container before creating the app.
Check regional Flex availability, network capacity, extension support and the downstream service limits. This example installs no code, triggers or bindings.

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

Compare the proposed resources and [outputs](../../modules/compute/functions/README.md#usage) with the approved scope.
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

Confirm private package retrieval and a successful cold start. Verify a denied public request, the right audience on protected requests and a rejected storage write outside scope.
Deliver the same synthetic event twice. Check one durable outcome, scale pressure and the stalled-trigger alert.

### Rollback

Pause producers and reconcile the checkpoint before restoring the previous package. Reprocess only missing business operations.

## Contributing

The project accepts [draft pull requests](../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../LICENSE).
