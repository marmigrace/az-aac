# SQL Server registration for a Windows virtual machine example

Register one existing SQL Server on Windows host with pay-as-you-go licensing.

## Overview

**Registration can change billing and connectivity. Changing the VM or licence type can replace the registration.**

Read the [resource standard](../../../../architecture/standards/database-engines-on-vms.md). Use the [data module](../../modules/data/database-engines-on-vms/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/mssql_virtual_machine) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Arrange [database backups](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/backup-restore) before use to recover from application or user error.
Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Check that the VM is eligible, unregistered and ready for the SQL IaaS Agent extension. Import existing registrations separately. Verify PAYG entitlement.

## Install

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

Use the example only from an authorised checkout. Provide `subscription_id` and all [service inputs](variables.tf) through private deployment settings.
Configure a separate state key with Microsoft Entra authentication and scoped blob permissions.
The protected backend file supplies the storage account, container and key.

```sh
terraform init -input=false -backend-config="$BACKEND_FILE"
```

| Input | Contract |
| --- | --- |
| `tags` | Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case. |
| `virtual_machine_id` | Supply the resource ID of an existing private Windows SQL Server VM. |
| `licence_review_ref` | Give a PAYG licence review reference of 4 to 64 letters, digits, dots, dashes or underscores. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Confirm registration, the billing model and private listener. Prove a permitted encrypted login and a rejected connection from outside the client network.

## Repository Structure

See the [configuration](main.tf), [inputs](variables.tf) and [mock plans](tests/baseline.tftest.hcl).

## Testing

```sh
terraform test
```

Run the mock plans in both directories. Keep synthetic values out of live deployments.
Azure tests have not run. Verify privileges, cost, recovery and cleanup with the owner before approval.

## Contributing

Open a draft pull request linked to an issue. Review changes to defaults and replacement behaviour before upgrading the provider.

## Security

The VM owner retains host tags and firewall rules. PRIVATE alone cannot establish client isolation. Separate engine accounts, backups, audit and failover remain external. This profile excludes Oracle and Linux.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
