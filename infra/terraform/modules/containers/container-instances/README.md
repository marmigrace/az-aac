# Private Linux container job

Request a private Azure Container Instances group to run one job from an approved image digest.

## Overview

A restart or replacement can erase local files. Even [Never](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-restart-policy) permits retries after a failed exit.
The task must reject duplicate commits in an external store. Keep the old digest available for rollback.
This profile mounts no storage. It requests one processor and 1.5 GB of memory.
Verify regional support, Linux x64 compatibility, load and completion time separately.

**Deployment blocked.** [AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/container_group) warns against managed identities with virtual networks.
The [tagged provider fixture](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/containers/container_group_resource_test.go#L991) combines them.
[Microsoft's private pull guide](https://learn.microsoft.com/en-us/azure/container-instances/using-azure-container-registry-mi) requires trusted registry services, which the [existing module](../container-registry/main.tf) disables.
The direct provider exposes both identity fields and the network configuration for testing without adding another dependency.
No wrapper resolves these support or access decisions.

Source review on 13 December 2026 covered the linked documentation and the provider at the pinned version.

## Prerequisites

All inputs are required. Supply `name`, `resource_group_name`, lowercase `location`, `subnet_id`, `identity_id` and `tags`.
Use an existing user-assigned managed identity.
Set non-blank `owner`, `cost_centre`, `environment` and `data_classification` tags from the approved catalogue.

The network owner supplies a [dedicated delegated subnet](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-virtual-network-concepts) with a network address translation gateway.
Use Azure-provided name resolution and linked private zones. Place the registry private endpoint on a separate subnet.
Confirm outbound paths and deny inbound traffic, including from the virtual network.
The [private address object requires ports](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-reference-yaml).
The model declares private TCP 443. Require a job with no listener.
Supply verified `bypass_approval_reference` and `support_reference` records. Terraform only rejects blank text.
Do not change the existing registry. Obtain a separately approved variant and resolve support for the exact provider and platform combination.

## Install

Run in a clean copy with Terraform 1.7 or later in the 1.x series and the pinned AzureRM 4.81.0 provider available.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/container-instances/README.md).
From this module directory, inspect the root wiring before supplying any live values.

```sh
cat ../../../examples/container-instances/main.tf
```

Supply the Azure Container Registry login hostname in `registry_server`, a lowercase `repository` path and the approved `image_digest` including `sha256:`.
Verify the image scan, build record and release decision against the full `image` output.
Use `id` for container group inventory. Neither output identifies a VM to protect.

## Repository Structure

[Inputs](variables.tf), [resources](main.tf), [outputs](outputs.tf), [version constraints](terraform.tf) and [mock tests](tests/requirements.tftest.hcl).

## Testing

```sh
terraform fmt -check -recursive
terraform validate
terraform test
```

The tests inspect proposed settings with a mock provider. Azure deployment and live tests are **NOT RUN**.
Recheck provider changes and replacement behaviour against the [container-instances pattern](../../../../../architecture/patterns/containers/containers-containerinstances-standard.md) before upgrading.

## Contributing

The project accepts [draft pull requests](../../../../../CONTRIBUTING.md) through intake.

## Security

The job and registry pull share one identity. Grant only the required image pull and job permissions.
Reject any image needing registry passwords, mounted storage keys or a plaintext connection.
Require a fresh private pull, an expected access refusal, a failed exit and a restart exercise before release.
With [repository conditions](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-rbac-abac-repository-permissions), test a repository outside the permitted scope.
With registry-wide `AcrPull`, test a separate authorised test registry where the identity has no grant.
Check [GR-001 to GR-003 coverage](../../../../../architecture/standards/all-resources/coverage.yaml) separately.
Keep identifiers, plans and state in protected storage.

## Licence

[MIT](../../../../../LICENSE).
