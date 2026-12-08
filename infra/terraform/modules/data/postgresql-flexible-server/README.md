# PostgreSQL flexible server module

Creates one Azure Database for PostgreSQL flexible server with the Azure
Verified Module
[`Azure/avm-res-dbforpostgresql-flexibleserver/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-dbforpostgresql-flexibleserver/azurerm/0.3.0)
0.3.0 (Terraform 1.9+). The module is before version 1.0.

**Always on:** public network access off, no firewall rules, private endpoint
with a private DNS zone, Microsoft Entra authentication only. The Microsoft
module's own default firewall rule allows every IPv4 address, so do not remove
these settings. Telemetry is off.

**Defaults you can change:** zone-redundant high availability, 7 days of backup
retention, no geo-redundant backup (set at creation only), maintenance Sunday
00:00. Burstable sizes are rejected.

**You supply:** resource group, subnet, private DNS zone, Entra administrator,
size, version, storage and tags. It creates no databases, server parameters,
alerts or policy assignments. `diagnostic_settings` and `lock` are optional.

Tests use mock providers and check the values passed to the Microsoft module.
No plan or deployment against Azure has been run. Automated policy checks for
this module are not written yet.
