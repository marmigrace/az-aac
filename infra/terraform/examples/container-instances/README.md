# Private Linux container job example

Request a private Azure Container Instances group to run one job from an approved image digest.

## Overview

**Azure exercise blocked.** Resolve provider support and the registry bypass approval first.
A retry can repeat work. Refuse the exercise if the job cannot prevent duplicate writes or retain its external checkpoint.

## Prerequisites

Supply `subscription_id` privately plus all [module inputs](../../modules/containers/container-instances/README.md#prerequisites).
The provider does not register resource providers. Check registration, permissions, region, cost and recovery approvals first.
Keep a separate state key for this example.

## Install

Run in a clean copy with Terraform 1.7 or later in the 1.x series and the pinned AzureRM 4.81.0 provider available.

```sh
terraform init -backend=false -input=false
```

## Usage

Review the [pattern](../../../../architecture/patterns/containers/containers-containerinstances-standard.md) before using real inputs.
Use the [mock fixture](tests/example.tftest.hcl) for input shapes only. Its identifiers and release values are synthetic.
For an authorised exercise, use a clean checkout and an existing protected Azure Storage backend.
Supply `resource_group_name`, `storage_account_name`, `container_name`, `key` and `use_azuread_auth = true` in a private backend file.
Use a short-lived identity. Keep both files and any plans outside the repository.
Set `BACKEND_FILE`, `INPUT_FILE` and `PLAN_FILE` to their protected absolute paths.

```sh
terraform init -input=false -backend-config="${BACKEND_FILE:?}"
terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"
```

Expect only one private Linux group, one identity for execution and pull, the approved digest and no volumes.
Check `image` against the release. Query `id` for events, termination and the exit code.
Verify no listener on private TCP 443. Test fresh pull, restart, deduplication and retrieval of the committed result externally.
Use the [operations runbook](../../../../architecture/runbooks/container-instances-operations.md) for rollback and recovery.

## Repository Structure

[Provider](providers.tf), [backend](backend.tf), [module call](main.tf), [inputs](variables.tf) and [outputs](outputs.tf).

## Testing

Run offline checks immediately after the backend-disabled installation in a separate clean directory.

```sh
terraform fmt -check -recursive
terraform validate
terraform test
```

All test runs use mock plans. Azure tests are **NOT RUN**.

## Contributing

The project accepts [draft pull requests](../../../../CONTRIBUTING.md) through intake.

## Security

Never commit credentials, real identifiers, state or plans. Check network, identity and telemetry independently of a successful deployment.

## Licence

[MIT](../../../../LICENSE).
