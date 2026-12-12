# Private Container Apps example

Use this Terraform root to check one environment and one app before an approved trial.

## Overview

**Deleting the environment interrupts its apps.** Keep a working image, its configuration and durable data outside this root.
The [module](../../modules/containers/container-apps/README.md) requires a private registry and separate subnets.
This example creates no shared services.

## Prerequisites

Read the [pattern](../../../../architecture/patterns/containers/containerapps-standard.md).
Use Terraform 1.11 or later within version 1 and the locked AzureRM 4.81.0.
For deployment, arrange an existing state container and a separate state key for this environment and app.
Pre-register the required resource providers. Use a workload identity with access to the group, subnets, DNS zone, pull identity, diagnostics and state.

## Install

Start in this directory. With the provider available locally, these checks require no Azure credentials.

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

For a separately authorised deployment, use a clean directory and two protected files outside the repository.
Set `BACKEND_FILE` to the backend file path. Include `storage_account_name`, `container_name` and `key`.
Set `INPUT_FILE` to the workload variable file path. Supply `subscription_id` and the [module values](variables.tf).
Authenticate to state with Microsoft Entra ID. Inspect the backend key and subscription before proceeding.

```sh
terraform init -input=false -backend-config="$BACKEND_FILE"
terraform validate
```

Follow the pattern for plan review, deployment and rollback. Test the private client path using `app_fqdn`.
Compare `image` and `latest_revision_name` with the approved release and the running revision.

## Repository Structure

`main.tf` calls one local module. [Outputs](outputs.tf) include resource IDs for operational checks.

## Testing

```sh
terraform fmt -check -recursive
terraform test
```

Both example tests must pass. Run the module tests separately.
Mock fixtures use synthetic names and identifiers. Never deploy them.

## Contributing

Draft pull requests need an implementation issue raised through [intake](../../../../AGENTS.md).

## Security

No credentials belong in configuration or output. Restrict state and plan access.
Check image authentication and named caller permissions before connecting clients.

## Licence

See the [repository licence](../../../../LICENSE).
