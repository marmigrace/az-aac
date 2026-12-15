# Database virtual machine module

Register SQL Server on an existing Windows VM or provision one Linux VM for SQL Server or Oracle.

## Overview

**Changing profiles can remove the registration or replace a virtual machine (VM). Use separate state for each host.**
The state move preserves the existing Windows registration at index zero. Setting `host` in that same state would deregister the Windows VM. Reject that plan and create the Linux host in a separate state.
Back up the database before changes. Removing the entire module also removes Terraform's data disk destruction safeguard.
The Linux option creates a billable VM, two empty managed disks and a private network interface. It installs no database.

Read the [resource standard](../../../../../architecture/standards/database-engines-on-vms.md). Use the [runnable example](../../../examples/database-engines-on-vms/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/mssql_virtual_machine) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Arrange [database backups](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/backup-restore) before use to recover from application or user error.
Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
For Windows, check agent eligibility and pay-as-you-go entitlement. Import existing registrations separately.
For Linux, approve the operating system, database version, image provenance, licences and backup plan before provisioning.
Use a generalised Generation 2 Azure Compute Gallery image version that supports secure boot and needs no marketplace purchase plan.
Check the selected VM size and zone for host encryption, trusted launch, disk support and capacity.
Supply an existing user-assigned identity, a private workload subnet and separate client and administrator hosts.
The network owner must check routing, outbound controls and effective subnet rules.

## Install

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

Prepare [module inputs](variables.tf) in the calling root. Check formatting before changing the profile.

```sh
terraform fmt -check -recursive
```

| Input | Contract |
| --- | --- |
| `tags` | Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case. |
| `virtual_machine_id` | For Windows registration only. Omit `host`. The state move preserves the original registration at index zero. |
| `host` | For Linux only. Omit `virtual_machine_id`. Choose `sqlserver` or `oracle` and fill in the [host inputs](host-inputs.tf). |
| `licence_review_ref` | Give an engine and host licence review reference of 4 to 64 letters, digits, dots, dashes or underscores. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
For Windows, confirm registration, the billing model and private listener.
For Linux, check the [two mock profiles](tests/hosting.tftest.hcl). Replace the synthetic addresses, identifiers and public key before use.
Use `host_profile` for the planned Linux settings. Windows registration outputs are null for Linux.
Confirm data disk 0 and log disk 1 before mounting. Never initialise disks containing data.
Have the database owner install and license the engine, configure encrypted listeners and test backup recovery.
Prove an encrypted login and a rejected connection from outside the client network.

## Repository Structure

See the [configuration](main.tf), [inputs](variables.tf) and [mock plans](tests/baseline.tftest.hcl).

## Testing

```sh
terraform test
```

Run the mock plans in both directories. Keep synthetic values out of live deployments.
Azure tests have not run. Verify privileges, cost, recovery and cleanup with the owner before approval.

| Standard | Configuration tested | Owner checks |
| --- | --- | --- |
| DBVM-STD-001 and DBVM-STD-002 | Private interface and separate inbound clients | Effective rules, listener and administrative isolation |
| DBVM-STD-016 and DBVM-STD-018 | Versioned image and mandatory review references | Vendor support and actual licence rights |
| DBVM-STD-019 and DBVM-STD-020 | Separate disk sizes and resource tags | Measured performance and allocation values |
| DBVM-STD-008 to DBVM-STD-011 | Outside Terraform | Rehearse native recovery after host loss for the selected engine |

## Contributing

Open a draft pull request linked to an issue. Review changes to defaults and replacement behaviour before upgrading the provider.

## Security

The Linux interface allows one administrative host on TCP 22 and a separate client on TCP 1433 for SQL Server or 1521 for Oracle.
It denies other inbound traffic. Use one private IPv4 /32 per host. Documentation ranges serve mock tests only.
Supply only an Ed25519 public key. Keep credentials out of state and images.
The Windows registration does not manage host firewall rules. The database owner checks effective isolation for both profiles.
This single-host design provides no replication or failover.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../../LICENSE).
