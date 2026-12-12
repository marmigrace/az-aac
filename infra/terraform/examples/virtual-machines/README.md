# Private Ubuntu virtual machine example

Run one replaceable Ubuntu 22.04 Generation 2 virtual machine (VM) in one approved zone.

## Overview

The example deletes the disposable operating system disk with the VM.
Never use it for retained disks. Rehearse replacement and confirm a usable recovery point before removing the source.
The network owner retains the interface.

## Prerequisites

Supply `subscription_id` privately plus all [module inputs](../../modules/compute/virtual-machines/README.md#prerequisites).
The provider does not register resource providers. Check registration, permissions, region, cost and recovery approvals first.
Keep a separate state key for this example.
Review network translation and load balancer paths outside Terraform. Stop until the network owner rules out public management.

## Install

Run in a clean copy with Terraform 1.7 or later in the 1.x series and the pinned AzureRM 4.81.0 provider available.

```sh
terraform init -backend=false -input=false
```

## Usage

Review the [pattern](../../../../architecture/patterns/compute/compute-vm-standard.md) before using real inputs.
Use the [mock fixture](tests/example.tftest.hcl) for input shapes only. Its identifiers and release values are synthetic.
For an authorised exercise, use a clean checkout and an existing protected Azure Storage backend.
Supply `resource_group_name`, `storage_account_name`, `container_name`, `key` and `use_azuread_auth = true` in a private backend file.
Use a short-lived identity. Keep both files and any plans outside the repository.
Set `BACKEND_FILE`, `INPUT_FILE` and `PLAN_FILE` to their protected absolute paths.

```sh
terraform init -input=false -backend-config="${BACKEND_FILE:?}"
terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"
```

Expect a read of the existing network interface and one VM with no new network or identity resources.
Match `id`, `location`, `zone` and `image_urn` to the release.
Test an authorised private login, a refused public route and a guest heartbeat interruption before trusting the VM.
Use the [operations runbook](../../../../architecture/runbooks/virtual-machines-operations.md) for rollback and recovery.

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
