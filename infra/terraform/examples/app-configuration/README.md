# Private App Configuration store example

Create one Standard store with purge protection and Microsoft Entra data access.

## Overview

Decide retention before creation. Changing it can replace the store. Purge protection can delay reuse of its name.
The example provider disables purge on removal and automatic recovery. Preserve these settings in any other calling root.

## Prerequisites

Use `subscription_id` and the required [module inputs](../../modules/integration/app-configuration/README.md#prerequisites).
Confirm resource provider registration, cost approval and the [profile boundaries](../../../../architecture/pattern-catalogue.md#integration-appconfiguration-standard).
Use the [mock fixture](tests/baseline.tftest.hcl) to understand the input shape. Never deploy its synthetic values.

Review the retention period and recovery objective before requesting a store. Keep independent exports of settings and labels.
The network owner supplies private endpoints and DNS. Give read-only clients the App Configuration Data Reader role at the agreed scope.
Keep secrets in Key Vault and migrate key-based clients before cutover.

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

Compare the proposed resources and [outputs](../../modules/integration/app-configuration/README.md#usage) with the approved scope.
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

Test an authorised private read, a denied writer action from the reader and a rejected public request.
Restore an export in isolation, exercise stale configuration behaviour and verify an alert on a protected setting change.

### Rollback

Route clients to the last tested configuration revision. Reconcile labels, flags and Key Vault references before resuming normal refresh.

## Contributing

The project accepts [draft pull requests](../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../LICENSE).
