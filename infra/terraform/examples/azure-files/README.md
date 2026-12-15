# Private Azure Files example

Create a classic Azure Files share for domain-joined Windows clients.

## Overview

**Deleting the account can remove every local recovery point.** Changing the share name or protocol replaces the share.
Test an independently protected copy before accepting data. Share soft delete cannot restore overwritten files.

Use the [pattern](../../../../architecture/patterns/data/files-standard.md) and [runbook](../../../../architecture/runbooks/azure-files.md) together.
Azure tests are **NOT RUN**. Complete the foundation proof, cost review and authorisation first.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the locked AzureRM 4.81.0.
Pre-register Microsoft.Storage, Microsoft.Network, Microsoft.Insights and Microsoft.Authorization where applicable.
Grant the deployer account and file service management, share management, endpoint creation and approval, subnet join, zone join and diagnostics.
Control lock removal separately. Avoid granting listKeys. Give the client only the approved share role and directory permissions.
Keep the external recovery copy in a separate security boundary. Azure Backup requires key access, disabled in this candidate.

## Install

Run in this directory with a verified provider package. These checks use no Azure backend.

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

In a separate authorised checkout, supply a protected `BACKEND_FILE` with `storage_account_name`, `container_name` and a unique `key`.
Use Microsoft Entra authentication and scoped state blob access.
Set `INPUT_FILE` to a private file containing `subscription_id` and the [workload inputs](variables.tf).

```sh
terraform init -input=false -backend-config="$BACKEND_FILE"
terraform validate
```

Follow the pattern to review the saved plan and perform an approved deployment.
Expect a locked storage account, a single SMB share, a file endpoint and file service log export.
Confirm the private address, encrypted mount, ticket type and denial for a second principal.
Verify unauthorised network denial and alert delivery. Compare restored content hashes, owner and permissions.
Test undelete on a disposable share separately. Stop writes before recovery.
Disconnect clients and retain an independent copy before approved lock removal and trial cleanup.

## Repository Structure

[Root](main.tf) calls one [module](../../modules/data/azure-files/README.md).
Review the [provider switches](providers.tf) and [outputs](outputs.tf).

## Testing

```sh
terraform fmt -check -recursive
terraform test
```

Use only the supplied plan tests with the mock provider. Run them in both directories.
A pass cannot establish live connectivity, effective access, recovery or cost.

## Contributing

Open a draft pull request linked to the implementation issue. A second reviewer checks the standard before merge.

## Security

Keep raw state and plans private. Use a separate state key per trial.
Never turn a mock fixture into deployment inputs. Follow the runbook for rollback and evidence retention.

## Licence

See the [repository licence](../../../../LICENSE).
