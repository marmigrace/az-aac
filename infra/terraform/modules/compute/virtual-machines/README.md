# Private Ubuntu virtual machine

Run one replaceable Ubuntu 22.04 Generation 2 virtual machine (VM) in one approved zone.

## Overview

Deletion of this VM can remove its operating system disk. The example explicitly enables that behaviour.
Keep durable data elsewhere. Stop if the VM has a retained disk, an unverified backup or a dependency on its current identity.
Changes to the image, zone, security profile or bootstrap key can replace the VM.
Prove a new VM on its own interface before switching clients. Keep the old route until rollback is no longer needed.

Use [AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/linux_virtual_machine) directly to test the VM settings and check the external interface before attachment.
This keeps network creation and role assignment outside the module without adding a wrapper dependency.
The [provider documentation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/linux_virtual_machine.html.markdown) describes replacement and disk removal.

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

Supply `zone` and a same-subscription `network_interface_id` in `subnet_id`.
The network owner provides the unattached interface, approved private access, explicit outbound routes and tags.
The [interface lookup](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/network/network_interface_data_source.go) checks its ID, region and every IP configuration.
It rejects public IP addresses. The [provider mapping](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/network/network_interface_resource.go#L657) omits inbound translation rules.
A mock can supply them, so a passing rejection test cannot verify the real path.
Before any live plan, the network owner must inspect every load balancer association, frontend rule and effective security rule.
Reject inbound translation and public management paths. Keep the output private.

```sh
az network nic show --ids "$NIC_ID" --query 'ipConfigurations[].{nat:loadBalancerInboundNatRules,pools:loadBalancerBackendAddressPools}'
```

Check Trusted Launch, secure boot, virtual trusted platform module and encryption at host support for the image and size.

## Install

Run in a clean copy with Terraform 1.7 or later in the 1.x series and the pinned AzureRM 4.81.0 provider available.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/virtual-machines/README.md).
From this module directory, inspect the root wiring before supplying any live values.

```sh
cat ../../../examples/virtual-machines/main.tf
```

Read `id` as the Azure resource ID for the separate Backup input `source_vm_id`.
Use `location`, `zone` and `image_urn` for placement and release checks.
Record the actual VM ID privately. Never substitute the VM's internal unique identifier.

## Repository Structure

[Inputs](variables.tf), [resources](main.tf), [outputs](outputs.tf), [version constraints](terraform.tf) and [mock tests](tests/requirements.tftest.hcl).

## Testing

```sh
terraform fmt -check -recursive
terraform validate
terraform test
```

The tests inspect proposed settings with a mock provider. Azure deployment and live tests are **NOT RUN**.
Recheck provider changes and replacement behaviour against the [virtual-machines pattern](../../../../../architecture/patterns/compute/compute-vm-standard.md) before upgrading.

## Contributing

The project accepts [draft pull requests](../../../../../CONTRIBUTING.md) through intake.

## Security

A managed boot log aids diagnosis. It cannot detect a missing guest heartbeat.
Arrange guest patching, Defender coverage, sign-in logs, alerts and an isolated recovery exercise.
Check the attached disk and interface tags independently.
Check [GR-001 to GR-003 coverage](../../../../../architecture/standards/all-resources/coverage.yaml) separately.
Keep identifiers, plans and state in protected storage.

## Licence

[MIT](../../../../../LICENSE).
