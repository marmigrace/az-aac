# Isolated VM Image Builder template example

Register a pinned Ubuntu image template for candidate builds in one region.

## Overview

The root creates a template with automatic builds disabled. A separately authorised build incurs staging and image storage costs.
Deleting the deployment record keeps the nested template. Inspect the staging group and candidate outputs before any cleanup.

## Prerequisites

Use `subscription_id` and the required [module inputs](../../modules/compute/vm-image-builder/README.md#prerequisites).
Confirm resource provider registration, cost approval and the [profile boundaries](../../../../architecture/pattern-catalogue.md#compute-imagebuilder-standard).
Use the [mock fixture](tests/baseline.tftest.hcl) to understand the input shape. Never deploy its synthetic values.

Supply two distinct subnets in the same virtual network. Reserve and delegate the container subnet separately.
Verify the regional Marketplace version, VM quota, staging permissions, egress restrictions and an existing candidate gallery image definition.
Restrict the build identity to its duties. It must have no production publishing rights. Isolate candidate readers from production consumers.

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

Compare the proposed resources and [outputs](../../modules/compute/vm-image-builder/README.md#usage) with the approved scope.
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

Inspect the nested resource and check no automatic build started. Under separate approval run a single build, confirm both subnet assignments and record the candidate version.
Boot an isolated machine, verify the vulnerability gate rejects failures, measure the build and check staging charges.

### Rollback

Keep the last approved gallery version available. If a candidate fails, quarantine it and restore consumers to the approved version without rebuilding it.

## Contributing

The project accepts [draft pull requests](../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../LICENSE).
