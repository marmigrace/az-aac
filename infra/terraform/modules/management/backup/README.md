# Daily backup for a standalone Linux VM

Protect one Azure virtual machine (VM) with a dedicated Enhanced policy in an existing Recovery Services vault.

## Overview

Reducing retention can prune older points. Once enabled, Enhanced protection cannot revert to Standard.
Never assume that a VM deletion, a policy replacement or a recovery point deletion can be reversed.
Both managed resources use `prevent_destroy`. It cannot stop an in-place retention cut, an out-of-band deletion or removal of the configuration itself.
The example asks the provider to retain data if protection stops. Charges and retention duties can continue.

Use [AzureRM 4.81.0 policy](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/backup_policy_vm)
and [protected VM](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/backup_protected_vm) directly.
This boundary owns only a policy and protection binding. A vault deployment module would take ownership of an existing service.
Review the [tagged policy](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/backup_policy_vm.html.markdown)
and [binding](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/backup_protected_vm.html.markdown)
before upgrading. Compare deletion flags, state handling, replacement plans and retained recovery points.

## Prerequisites

Use the [Backup pattern](../../../../../architecture/patterns/management/management-backup-standard.md) before creating the first item.
Confirm single-region redundancy, encryption, network access, soft delete, independent Resource Guard and the approved immutability state.
The [vault lookup](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/recovery_services_vault) cannot verify those controls.
Check vault locks separately. A lock on the service snapshot group can break cleanup.
Do not combine this profile with zone-to-zone Site Recovery on the same VM.

| Input | Required value |
| --- | --- |
| `source_vm_id` | Full ID from the [VM example](../../../examples/virtual-machines/README.md). Check the standalone Linux source and all disks separately |
| `vault_name`, `vault_resource_group_name` | Existing Recovery Services vault and its group in the VM region and subscription |
| `policy_name` | New dedicated policy name with 3 to 50 letters or digits, starting with a letter |
| `backup_time_utc` | Daily UTC start in half-hour steps from 00:00 to 23:30 |
| `retention_days` | Approved whole days from 7 to 365. The upper limit is a profile choice |

This profile sets two days of instant restore snapshots. Reject it if daily backup or the selected retention cannot meet the data owner's objectives.

## Install

Use Terraform 1.11 or later within 1.x and the pinned provider. In a clean module directory run

```sh
terraform init -backend=false -input=false
```

## Usage

Pass the reviewed ID privately between independent roots. Do not link their states.
Inspect the [example](../../../examples/backup/README.md) from this directory.

```sh
cat ../../../examples/backup/main.tf
```

Read `policy_id`, `protected_item_id` and `schedule` to compare the request with actual jobs and points.
The [resource lookup](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/resources) checks identity and location.
It cannot distinguish Flexible scale set members, an existing replication relationship or an unsupported guest.

## Repository Structure

`main.tf` contains both reads and writes. The variable and output files define the interface.

## Testing

Run `terraform fmt -check -recursive`, `terraform validate` and `terraform test` here.
[Mock tests](tests/backup.tftest.hcl) cover BAK-STD-001, BAK-STD-008 and BAK-STD-009 settings.
They cannot prove protection, recovery time or client access. Use the [runbook](../../../../../architecture/runbooks/backup-operations.md) for those checks.

## Contributing

Submit changes by draft pull request after intake and independent review.

## Security

Restrict state and plans. Grant protection and restore rights separately. Never store keys or real identifiers in fixtures.

## Licence

[MIT](../../../../../LICENSE).
