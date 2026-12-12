# Flexible Linux scale set

Run replaceable Ubuntu workers across two or three zones with operator-controlled capacity and upgrades.

## Overview

Scale-in can delete a busy worker. An operating system disk is disposable and this model attaches no data disks.
Keep all committed results elsewhere. Drain every possible removal candidate before lowering capacity.
Inventory surviving disks and interfaces after removal. The module cannot guarantee their deletion or retention.
Changing orchestration, fault domain count or upgrade mode, or removing a zone, needs a replacement review.

The [AzureRM 4.81.0 Flexible resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/orchestrated_virtual_machine_scale_set) exposes the exact model and health extension for mock tests.
Using it directly avoids a separate VM module or a wrapper that also manages networking.
The [tagged schema](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/orchestrated_virtual_machine_scale_set.html.markdown) has no scale-in selection or disk delete option for this profile.

Source review on 13 December 2026 covered the linked documentation and the provider at the pinned version.

## Prerequisites

All inputs are required. Supply `name`, `resource_group_name`, lowercase `location`, `subnet_id`, `identity_id` and `tags`.
Use an existing user-assigned managed identity.
Set non-blank `owner`, `cost_centre`, `environment` and `data_classification` tags from the approved catalogue.
Choose a supported x64 `size` and pin `image_version` from the [Marketplace listing](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/cli-ps-findimage).
The family is `Canonical:0001-com-ubuntu-server-jammy:22_04-lts-gen2`. Never use `latest`.
Check [host encryption](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-host-based-encryption-portal) registration and support.
Supply `admin_username` and a single Ed25519 `ssh_public_key` without a comment.
Approve and audit the local bootstrap route separately. The module does not configure Microsoft Entra sign-in.

Set `zones` to two or three distinct supported zones.
Supply `capacity` as whole numbers with zone count ≤ `minimum` ≤ `desired` ≤ `maximum` ≤ 100.
The ceiling limits this example. It says nothing about available quota.
Only `desired` goes to Azure. Verify spare addresses in `subnet_id`, quota, headroom and absence of external autoscale rules.
Strict zone balance can block allocation. The [health extension](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-health-extension) requires an application on guest loopback at `http://127.0.0.1:8080/health`.
The workload owner installs it separately. Expect unhealthy workers until that endpoint succeeds.

## Install

Run in a clean copy with Terraform 1.7 or later in the 1.x series and the pinned AzureRM 4.81.0 provider available.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/vm-scale-sets/README.md).
From this module directory, inspect the root wiring before supplying any live values.

```sh
cat ../../../examples/vm-scale-sets/main.tf
```

Read `instances` as requested capacity, `image_urn` as the model version and `id` as the scale set ID.
A scale set ID cannot act as a standalone Backup source.
Use manual upgrade batches. Pause on failed health and restore both the last approved image and model before retrying.
Check existing workers individually. New workers can receive a newer version before the fleet is updated.

## Repository Structure

[Inputs](variables.tf), [resources](main.tf), [outputs](outputs.tf), [version constraints](terraform.tf) and [mock tests](tests/requirements.tftest.hcl).

## Testing

```sh
terraform fmt -check -recursive
terraform validate
terraform test
```

The tests inspect proposed settings with a mock provider. Azure deployment and live tests are **NOT RUN**.
Recheck provider changes and replacement behaviour against the [vm-scale-sets pattern](../../../../../architecture/patterns/compute/compute-vmss-standard.md) before upgrading.

## Contributing

The project accepts [draft pull requests](../../../../../CONTRIBUTING.md) through intake.

## Security

The module configures private interfaces and no automated repair.
Keep the health endpoint local and free of sensitive data. Encrypt traffic leaving the guest.
Check the effective instance, interface and disk tags after scale-out. Test refused access on a new worker.
Check [GR-001 to GR-003 coverage](../../../../../architecture/standards/all-resources/coverage.yaml) separately.
Keep identifiers, plans and state in protected storage.

## Licence

[MIT](../../../../../LICENSE).
