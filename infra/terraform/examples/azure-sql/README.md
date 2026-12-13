# Private Azure SQL Database example

Use this Terraform root to check a new logical server and one zone-redundant database.

## Overview

**Deleting the server also deletes the databases.** Terraform can remove the server lock.
Protect retained data and verify a separate restore before any planned replacement.
The [module](../../modules/data/azure-sql/README.md) excludes Managed Instance and long-term retention.

## Prerequisites

Read the [pattern](../../../../architecture/patterns/data/azuresql-standard.md).
Use Terraform 1.11 or later within version 1 and the locked AzureRM 4.81.0.
For deployment, arrange existing state storage and a unique key for this server.
Pre-register resource providers and verify subscription-level Defender for SQL.
The deployment identity needs SQL, Entra administrator configuration, audit, vulnerability assessment, lock, diagnostic, endpoint, subnet, DNS zone and state permissions.

## Install

Start in this directory. With the provider available locally, these checks require no Azure credentials.

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

For a separately authorised deployment, use a clean directory and two protected files outside the repository.
Set `BACKEND_FILE` to the backend file path with `storage_account_name`, `container_name` and `key`.
Set `INPUT_FILE` to the workload variable file path. Supply `subscription_id` and the [module values](variables.tf).
Use Microsoft Entra ID for state. Inspect the subscription, administrator group and state key before proceeding.

```sh
terraform init -input=false -backend-config="$BACKEND_FILE"
terraform validate
```

Follow the pattern for plan review, deployment and restore. Connect to `server_fqdn` and `database_name` from an authorised private client.
Verify encryption and certificate validation, including on the restored database.

## Repository Structure

`main.tf` calls one local module. [Outputs](outputs.tf) identify the SQL, network, lock and diagnostic resources.

## Testing

```sh
terraform fmt -check -recursive
terraform test
```

Both example tests must pass. Repeat in the module directory.
The mock tests cannot verify authentication, routing, backup availability or recovery time.

## Contributing

Draft pull requests need an implementation issue raised through [intake](../../../../AGENTS.md).

## Security

Keep all credentials outside these inputs. Restrict state, plans and access to audit logs.
Use a separate database principal for the application and test denial of administrative access.

## Licence

See the [repository licence](../../../../LICENSE).
