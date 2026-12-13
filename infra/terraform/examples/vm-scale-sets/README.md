# Flexible Linux scale set example

Run replaceable Ubuntu workers across two or three zones with operator-controlled capacity and upgrades.

## Overview

Scale-in, reimaging or replacement can destroy local changes. Drain and checkpoint before removing any worker.
Do not attach autoscale or automatic repair to the example.

## Prerequisites

Supply `subscription_id` privately plus all [module inputs](../../modules/compute/vm-scale-sets/README.md#prerequisites).
The provider does not register resource providers. Check registration, permissions, region, cost and recovery approvals first.
Keep a separate state key for this example.

## Install

Run in a clean copy with Terraform 1.7 or later in the 1.x series and the pinned AzureRM 4.81.0 provider available.

```sh
terraform init -backend=false -input=false
```

## Usage

Review the [pattern](../../../../architecture/patterns/compute/compute-vmss-standard.md) before using real inputs.
Use the [mock fixture](tests/example.tftest.hcl) for input shapes only. Its identifiers and release values are synthetic.
For an authorised exercise, use a clean checkout and an existing protected Azure Storage backend.
Supply `resource_group_name`, `storage_account_name`, `container_name`, `key` and `use_azuread_auth = true` in a private backend file.
Use a short-lived identity. Keep both files and any plans outside the repository.
Set `BACKEND_FILE`, `INPUT_FILE` and `PLAN_FILE` to their protected absolute paths.

```sh
terraform init -input=false -backend-config="${BACKEND_FILE:?}"
terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"
```

Expect one Flexible set, no public IP model, a manual upgrade policy, balanced zones and the requested count.
Compare `instances` and `image_urn` with every worker. Hold traffic until actual application health is visible.
Use `id` for scale set inventory only.
Use the [operations runbook](../../../../architecture/runbooks/vm-scale-sets-operations.md) for rollback and recovery.

### Isolated health exercise

For a separately authorised probe test, use one disposable guest with Python 3 and no application or traffic.
In a private guest session, serve a single synthetic file on loopback.

```sh
probe_dir=$(mktemp -d) || exit 1
printf 'ready\n' > "$probe_dir/health"
python3 -m http.server 8080 --bind 127.0.0.1 --directory "$probe_dir"
```

Confirm the extension reports healthy after successful responses. Stop the server with Ctrl+C and observe a failed probe.
Confirm the next manual upgrade batch stays on hold.
Remove only the temporary file and empty directory in the same session.

```sh
rm -- "${probe_dir:?}/health"
rmdir -- "${probe_dir:?}"
```

This checks the local probe only. Repeat with the actual application's dependency check before accepting traffic.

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
