# Protect one existing Azure VM

Create a dedicated daily policy and request protection in a separately owned vault.

## Overview

Shortening retention risks permanent loss. Changing the VM or vault can replace protection.
Stop on replacement, removal, an unexpected existing item or a retention cut. Never use a blanket destroy for this root.

## Prerequisites

Use the six [module inputs](../../modules/management/backup/README.md#prerequisites) and the matching `subscription_id`.
Supply an approved, separate Azure Storage backend key. Register the required providers outside this root.
The operator needs read and list access on the source group, VM access, vault and policy permissions and access to the state blob.
See the [handover](../../../../docs/architecture/compute-recovery/claude-handover.md) for scope, restore rights and stop conditions.

## Install

Use Terraform 1.11 or later within 1.x and AzureRM 4.81.0. For offline tests in a clean directory run

```sh
terraform init -backend=false -input=false -lockfile=readonly
```

## Usage

The [test](tests/backup.tftest.hcl) shows synthetic inputs. Keep real inputs outside the repository.
After separate authorisation, verify the source privately with the Azure command-line interface.

```sh
az vm show --ids "$SOURCE_VM_ID" --query '{member:virtualMachineScaleSet.id,os:storageProfile.osDisk.osType,zone:zones,security:securityProfile}'
```

Stop if the read fails, membership is present or the approved standalone profile differs.
Check the current disk inventory, identity, guest agent, extension support, vault and protection inventory.
Exclude zone-to-zone replication. Then follow the [pattern](../../../../architecture/patterns/management/management-backup-standard.md).
Compare `schedule`, `policy_id` and `protected_item_id` with the effective service settings.
A completed job, a restored disk and a working application each require separate evidence.

## Repository Structure

The root calls only [the Backup module](../../modules/management/backup/README.md).
Its partial backend and provider retention settings are in [main.tf](main.tf).

## Testing

Run `terraform fmt -check -recursive`, `terraform validate` and `terraform test`. Every run uses plan mode with mock reads.
Use the [operations procedure](../../../../architecture/runbooks/backup-operations.md) only for a separately authorised exercise.

## Contributing

Submit a draft pull request through the repository intake process.

## Security

Use short-lived access. Keep state, recovery points and test artefacts isolated.
Review the [provider features](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/guides/features-block) before changing protection.

## Licence

[MIT](../../../../LICENSE).
