# PostgreSQL flexible server module

Creates one Azure Database for PostgreSQL flexible server with the Azure
Verified Module
[`Azure/avm-res-dbforpostgresql-flexibleserver/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-dbforpostgresql-flexibleserver/azurerm/0.3.0)
0.3.0 (Terraform 1.9+). The module is before version 1.0.

**Always on:** public network access off, no firewall rules, private endpoint
with a private DNS zone, Microsoft Entra authentication only. The Microsoft
module's own default firewall rule allows every IPv4 address, so do not remove
these settings. Telemetry is off.

## Defaults to check

| Setting | Default | Basis |
| --- | --- | --- |
| Maintenance window | Not set: Azure chooses it | [Azure system-managed schedule](https://learn.microsoft.com/azure/postgresql/configure-maintain/concepts-maintenance). Microsoft says to use a custom window for production |
| High availability | Zone redundant | [Recommendation table](../../../../../architecture/recommendations/postgresql.md). Has a cost |
| Backup retention | 7 days | Azure default; 7 to 35 allowed |
| Geo-redundant backup | Off | Azure default. Can only be set when the server is created |
| Diagnostics, lock | Off | Turn on when you supply a workspace or want the lock |

Burstable sizes are rejected because they have no high availability.

**You supply:** resource group, subnet, private DNS zone, Entra administrator,
size, version, storage and tags. It creates no databases, server parameters,
alerts or policy assignments. `diagnostic_settings` and `lock` are optional.

Tests use mock providers and check the values passed to the Microsoft module.
No plan or deployment against Azure has been run. Automated policy checks for
this module are not written yet.
