# PostgreSQL flexible server module

Creates one Azure Database for PostgreSQL flexible server with the Azure
Verified Module
[`Azure/avm-res-dbforpostgresql-flexibleserver/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-dbforpostgresql-flexibleserver/azurerm/0.3.0)
0.3.0 (Terraform 1.9+). The module is before version 1.0.

**Always on:** public network access off, no firewall rules, private endpoint
with a private DNS zone and the server's tags, Microsoft Entra authentication
only, encrypted connections required (`require_secure_transport` = `on`). The
Microsoft module's own default firewall rule allows every IPv4 address, so do
not remove these settings. Telemetry is off by default.

## Defaults to check

| Setting | Default | Basis |
| --- | --- | --- |
| Maintenance window | Not set: Azure chooses it | [Azure system-managed schedule](https://learn.microsoft.com/azure/postgresql/configure-maintain/concepts-maintenance). Microsoft says to use a custom window for production |
| High availability | Zone redundant | [Microsoft advice](../../../../../architecture/standards/postgresql.md#also-advised-by-microsoft). Has a cost |
| Backup retention | 7 days | Azure default; 7 to 35 allowed |
| Geo-redundant backup | Off | Azure default. Can only be set when the server is created |
| Diagnostics, lock | Off | Turn on when you supply a workspace or want the lock |
| Storage autogrow | Off | Azure default. A full server [goes read-only](https://learn.microsoft.com/azure/postgresql/compute-storage/concepts-storage), so Microsoft says to use autogrow or scale up, and to set a storage alert |
| Require TLS | `on`, not configurable | [Azure default](https://learn.microsoft.com/azure/postgresql/security/security-tls) |
| Minimum TLS version | `TLSv1.2` | [Azure default](https://learn.microsoft.com/azure/postgresql/security/security-tls). Microsoft recommends `TLSv1.3`: set `ssl_min_protocol_version` if all clients support it |

Burstable sizes are rejected because they have no high availability. Versions
before 15 are rejected: version 14 leaves
[Azure standard support](https://learn.microsoft.com/azure/postgresql/configure-maintain/concepts-version-policy)
on 31 January 2027. Version 15 leaves it on 11 November 2027, so plan the next
upgrade. Servers left on version 14 move to paid
[Extended Support](https://learn.microsoft.com/azure/postgresql/configure-maintain/extended-support)
automatically.

## Before you turn on storage autogrow

Terraform keeps the `storage_mb` you give it. After Azure grows the storage,
the next plan asks for a smaller size. With AzureRM 4.27.0 or later,
[the provider replaces the server](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/postgresql_flexible_server)
to shrink it. **Replacement deletes the data.** Raise `storage_mb` to the
current size before you apply, and reject any plan that replaces the server.

## Inputs and responsibilities

**Derived name:** the private endpoint is `pep-<name>`.

**You supply:** resource group, subnet, private DNS zone, Entra administrator,
size, version, storage and tags. It creates no databases, alerts or policy
assignments, and sets only the two TLS server parameters.
`diagnostic_settings` and `lock` are optional. A diagnostic entry defaults to
`allLogs`, which has a charge; to pick categories, set `log_categories` and
`log_groups = []`. Both TLS parameters are
[dynamic](https://learn.microsoft.com/azure/postgresql/server-parameters/param-tls),
so changing them needs no restart.

Tests use mock providers. `scripts/tests/test_secure_module_settings.py` pins
the arguments passed to the Microsoft module; update it only after a security
review. No plan or deployment against Azure has been run.
[Policy checks](../../../../policy-as-code/PostgreSQL.md) cover part of the
guardrails and have not been run against a real plan.

New zone-redundant high availability is not available in every region and has
been temporarily blocked in some. Check the
[service overview](https://learn.microsoft.com/azure/postgresql/overview) for
your region before you choose it. The same page also says new server
deployments are blocked in the marked regions, so confirm with Microsoft that
you can create a server there.
