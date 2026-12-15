# Event Grid namespace and topic example

Create a Standard namespace and one namespace topic for the private pull design.

## Overview

Removing the topic can lose pending events. Archive payloads and reconcile outstanding deliveries before changing a topic or shortening retention.

## Prerequisites

Use `subscription_id` and the required [module inputs](../../modules/integration/event-grid/README.md#prerequisites).
Confirm resource provider registration, cost approval and the [profile boundaries](../../../../architecture/pattern-catalogue.md#integration-eventgrid-standard).
Use the [mock fixture](tests/baseline.tftest.hcl) to understand the input shape. Never deploy its synthetic values.

Size throughput against measured fan-out and quota. The network owner supplies a namespace private endpoint and DNS.
Keep the namespace network protocol preference at IPv4 and confirm it before creating the endpoint.
Before publishing, provide a queue subscription, filtered event contract and an authorised managed identity for protected Blob dead-letter writes.
Check delivery permissions, consumer settlement and the independent dead-letter retention period.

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

Compare the proposed resources and [outputs](../../modules/integration/event-grid/README.md#usage) with the approved scope.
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

Publish a synthetic CloudEvent privately, pull it and acknowledge only after a durable write. Confirm public and unauthorised requests fail.
Exercise duplicate handling, delivery expiry, dead-letter alerts and replay before allowing traffic.

### Rollback

Pause publishers. Preserve the previous subscription until the replay owner reconciles pending deliveries, duplicates and dead letters.

## Contributing

The project accepts [draft pull requests](../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../LICENSE).
