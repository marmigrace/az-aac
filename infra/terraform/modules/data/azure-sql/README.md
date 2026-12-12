# Private Azure SQL Database module

Create one logical server and one General Purpose database for private, Microsoft Entra-only access.

## Overview

**Deleting the server deletes all databases on it.** This variant has no long-term retention.
Do not count on point-in-time recovery after server deletion. Terraform can remove its own lock.
Reject unexpected delete or replace actions, including changes to server name, group or region.
Shorter retention can remove recovery points. Test drivers before enforcing the minimum TLS version.

The [pattern](../../../../../architecture/patterns/data/azuresql-standard.md)
uses the Proxy connection policy for restricted clients. The database requests `GP_Gen5_2`, zones, service-managed encryption and zone-redundant backups.
Managed Instance requires its own implementation.

[Azure Verified Module for SQL Server 0.3.0](https://github.com/Azure/terraform-azurerm-avm-res-sql-server/blob/v0.3.0/main.tf)
supports the server and databases. Its server configuration lacks extended auditing through `master`.
Direct AzureRM resources let the module configure audit export before database creation and create the lock last.

## Prerequisites

- Use Terraform 1.11 or later within version 1 and AzureRM 4.81.0.
- Verify regional capacity and zone support for this database and its backups before committing funds.
  Microsoft lists General Purpose in selected regions. The provider documentation lists fewer supported tiers.
- Arrange the endpoint subnet, linked private zone, workspace and administrator group.
- Require the security owner to confirm existing subscription-level Defender for SQL and named alert recipients.
  The module enables Express vulnerability assessment. It cannot purchase or configure the subscription plan.
- Have the data owner approve retention, acceptable loss and downtime, and the restore exercise.

## Install

Run from this directory in a clean checkout. Use a trusted provider mirror offline.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [example root](../../../examples/azure-sql/README.md) for an authorised trial.
Review [inputs](variables.tf) and [outputs](outputs.tf) before planning.

```sh
terraform validate
```

| Inputs | Contract |
| --- | --- |
| `server_name`, `database_name`, `resource_group_name`, `location`, `tags` | New server and user database, existing group and lower-case region code. Include cost centre, owner, environment and data classification |
| `entra_administrator` | Group name in `login_username`, group `object_id` and `tenant_id`. Verify group type and membership separately |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | Existing local subnet and `privatelink.database.windows.net` zone resource IDs |
| `backup_retention_days` | 7 to 35 whole days. The seven-day minimum is a module choice |
| `log_analytics_workspace_id` | Existing approved workspace for server audit events, database errors, deadlocks, timeouts and Basic metrics |

## Repository Structure

`main.tf` defines SQL, assessment, audit, diagnostics and a CanNotDelete lock.
`network.tf` creates the private endpoint and DNS zone group.
Outputs identify the server and host, database and name, audit policy, log exports, endpoint and lock.

## Testing

```sh
terraform fmt -check -recursive
terraform test
```

Require every [mock run](tests/baseline.tftest.hcl) to pass. Repeat in the example.
On provider upgrade, recheck the zone flag, audit route, lock ordering and retention plan.
Before release, [restore to a separate database](../../../../../architecture/runbooks/azure-sql.md) and time application recovery.

## Contributing

Draft pull requests need an implementation issue raised through [intake](../../../../../AGENTS.md).

## Security

The [standard](../../../../../architecture/standards/azure-sql.md) requires checks beyond provisioning.
Use the normal server host name with certificate validation. Grant the application only the database actions it needs.
Verify restore settings, scan findings, audit delivery, workspace access and alert routing separately.

## Licence

See the [repository licence](../../../../../LICENSE).
