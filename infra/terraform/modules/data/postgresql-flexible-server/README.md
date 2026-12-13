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

## Apply one resource at a time

Apply with `terraform apply -parallelism=1 <plan file>`. The module makes
several server setting resources. In one real test run, a parallel apply failed
once with `ServerIsBusy` ("Cannot complete operation while server ... is busy
processing another operation") on one setting. The first run of the same code
had passed, so the failure was intermittent. The cause is not confirmed: the
likely one is that the server takes one setting change at a time. It worked if
the apply ends with `Apply complete!`. If it fails this way again, wait until
`az postgres flexible-server show --query state -o tsv` prints `Ready`, plan
again, check that the plan adds resources and changes or destroys none, then
apply that plan.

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

## How each requirement is tested

The Microsoft module outputs its private endpoints but not the server's
settings. So the proof is in two places. Both use mock providers and make no
Azure call.

| Requirement | Test run in `tests/baseline.tftest.hcl` | Test on the planned server |
| --- | --- | --- |
| PG-STD-001 | None | `test_pg_std_001_*`: public access off, no firewall rule |
| PG-STD-002 | `PG_STD_002_*`: endpoint count, subnet, `postgresqlServer` target and DNS zone group | None |
| PG-STD-003 | None | `test_pg_std_003_*`: secure transport on, TLS 1.2 floor, TLS 1.3 when asked |
| PG-STD-004 | None | `test_pg_std_004_*`: Microsoft Entra on, password off, no administrator login |
| PG-STD-005 | None | `test_pg_std_005_*`: General Purpose or Memory Optimized, zone-redundant by default |
| PG-STD-008 | `PG_STD_008_*`: private endpoint tags, and a missing tag rejected | `test_pg_std_008_*`: server tags |

The planned-server tests are in
[test_postgresql_planned_server.py](../../../../policy-as-code/opa/tests/test_postgresql_planned_server.py).
They are skipped where Terraform is not installed, and a skip proves nothing.

To run them, from this folder and then from the repository root:

```sh
terraform init -backend=false
terraform test
python -m pytest -q infra/policy-as-code/opa/tests/test_postgresql_planned_server.py
```

It worked when every run passes and pytest reports no skip.

The module does not set PG-STD-006, 007, 009, 010 or 011 on its own. Set
`diagnostic_settings` for PG-STD-006, `lock = {}` for PG-STD-007 and the backup
inputs for PG-STD-010. The
[runbook](../../../../../architecture/runbooks/postgresql.md#server-settings-check)
says how to check all five. These are stated gaps, not tested behaviour.

`scripts/tests/test_secure_module_settings.py` pins the arguments passed to the
Microsoft module. Update it only after a security review. The
[policy checks](../../../../policy-as-code/PostgreSQL.md) are partial. The
[Azure test](../../../../tests/azure/postgresql-flexible-server/README.md)
passed in `australiaeast` on 11 December 2026
([evidence](../../../../tests/azure/postgresql-flexible-server/evidence-2026-12-11.md)),
without high availability, a delete lock, or client connectivity tests.

New zone-redundant high availability is not available in every region and has
been temporarily blocked in some. Check the
[service overview](https://learn.microsoft.com/azure/postgresql/overview) for
your region before you choose it. The same page also says new server
deployments are blocked in the marked regions, so confirm with Microsoft that
you can create a server there.
