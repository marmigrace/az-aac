# Document Intelligence account example

Use one S0 Document Intelligence account for prebuilt document analysis.

## Overview

Changing the account kind or custom subdomain can require replacement. The example disables purge on removal.
Other callers must also set `features.cognitive_account.purge_soft_delete_on_destroy = false`. Do not depend on immediate name reuse.

## Prerequisites

Use `subscription_id` and the required [module inputs](../../modules/ai/ai-services/README.md#prerequisites).
Confirm resource provider registration, cost approval and the [profile boundaries](../../../../architecture/pattern-catalogue.md#ai-services-standard).
Use the [mock fixture](tests/baseline.tftest.hcl) to understand the input shape. Never deploy its synthetic values.

Approve the API, data classification, processing location, usage limits and representative acceptance samples.
Check service availability, the selected API version and outbound restriction support. Stop if the region cannot honour these controls.
Supply private DNS, a private endpoint and scoped Microsoft Entra permissions for the calling identity.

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

Compare the proposed resources and [outputs](../../modules/ai/ai-services/README.md#usage) with the approved scope.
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

Submit a synthetic document through the private path. Compare expected fields and accuracy, confirm key and public requests fail and verify the quota alert.
Check live outbound restrictions before processing any sensitive content.

### Rollback

Return callers to the previous approved account and API version. Reconcile page charges and completed document IDs before retrying.

## Contributing

The project accepts [draft pull requests](../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../LICENSE).
