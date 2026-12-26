---
title: "Private, Entra-only Azure Database for PostgreSQL baseline"
status: Recommended
date: "2026-12-08"
decision-makers:
  - "Architecture decision owner (role; confirm before acceptance)"
  - "Data platform owner (role; confirm before acceptance)"
  - "Security owner (role; confirm before acceptance)"
related:
  - "ADR-0001"
  - "GR-001"
  - "GR-002"
  - "GR-003"
---

# ADR-0003: Private, Entra-only Azure Database for PostgreSQL baseline

## Context

How clients reach and sign in to a PostgreSQL flexible server shapes every
client. Some server choices are also hard or impossible to change after
creation. The repository's
[module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md)
fixes or defaults them, so they need a recorded reason. Single-service Azure
test runs in Australia East on 11 and 12 December 2026 exercised the baseline
server and private endpoint only. High availability, module-set delete lock, private client
access, audit log delivery, failover and restore remain unverified.

The choice must meet private network paths (GR-001), encryption and TLS
(GR-002), identity and authentication (GR-004) and least privilege (GR-005).
Availability and recovery follow consumer need
(PG-REQ-003), and targets are inputs the adopting organisation supplies.
Redundancy and backup cost money (PG-REQ-004).

This decision assumes the workload is compatible with flexible server. The
adopting organisation supplies network, DNS and identity services.

## Options

Network access:

| Option | For | Against |
| --- | --- | --- |
| Private endpoint | Private path with no public access | Private DNS and network paths become dependencies |
| Public access with firewall rules | Simple connectivity | Conflicts with GR-001 |
| Virtual network integration | The server has an address inside the network | No private endpoints on a server while it uses it |

Authentication:

| Option | For | Against |
| --- | --- | --- |
| Microsoft Entra only | No database passwords | Clients that cannot use Entra tokens cannot connect |
| Passwords as well as Microsoft Entra | Supports clients and migration tools without token support | Adds secrets to store and rotate. The module has no input for it. |

## Decision

Use a private endpoint, with public network access off, no firewall rules and
Microsoft Entra authentication only. This is a repository recommendation, not a
Microsoft requirement. Microsoft describes
[Private Link](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link)
as a recommended alternative to virtual network integration.

The [PostgreSQL standard](../postgresql.md) says what each server must
have, including high availability. Check these choices and limits before you
create a server:

- Zone-redundant high availability is recommended for production, where region
  and capacity allow. Microsoft also
  [recommends it](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql).
  It needs General Purpose or Memory Optimized compute. The standby is billed at
  the same rate as the primary.
- New zone-redundant high availability is
  [temporarily blocked in several large regions](https://learn.microsoft.com/en-us/azure/postgresql/overview).
- Same-zone or no high availability costs less, or works where zone redundancy
  is unavailable. It does not tolerate zone loss, so record an exception for
  production.
- Encryption keys are chosen at creation. Use service-managed keys unless a
  documented requirement calls for customer-managed keys. Losing a
  customer-managed key makes the server inaccessible, and that option is not
  designed here.
- Geo-redundant backup can only be set at creation, in Azure regions that have a
  pair. Decide it from the regional recovery requirement. The module default is
  off, which is not a recommendation to leave it off.

## Consequences

- There are no database passwords to manage and no public path.
- High availability, where enabled across zones, fails over automatically.
- Clients that cannot use Microsoft Entra tokens cannot connect.
- Every client and operator depends on private DNS and network paths.

Evidence and traceability:

- Requirements PG-REQ-002 and PG-REQ-003, decisions PG-DEC-002 and PG-DEC-003 in
  the [reference architecture](../../reference-architectures/data/azure-database-for-postgresql-platform.md).
- The [pattern](../../patterns/data/private-postgresql-flexible-server.md) has
  maturity `buildable`.
- GR-001, GR-002, GR-003, GR-004 and GR-005: see the [coverage register](../all-resources/coverage.yaml).
- The [11 December 2026 Australia East test run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md)
  deployed the server and private endpoint, verified public access was disabled,
  detected and repaired a TLS change and removed the test group (with no high
  availability or delete lock). The
  [12 December 2026 diagnostics run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md)
  applied a diagnostic setting, but no database log row arrived during the
  923-second check. Private client access, audit log delivery, high
  availability, failover and restore remain unverified.
- The data platform team owns operations. The
  [restore runbook](../../runbooks/postgresql.md) is untested.

Follow-up:

- [ ] Service owner: supply availability, recovery point (RPO), recovery time
  (RTO) and regional recovery inputs.
- [ ] Data platform owner: check that clients and migration tools support
  Microsoft Entra authentication.
- [ ] Security owner: decide the key requirement, and accept or change this
  decision.
- [ ] Operations owner: rehearse the restore runbook.

Decision-makers and their authority are inputs the adopter supplies. Acceptance
is outstanding. Review this ADR when requirements, product behaviour or the
module change. It supersedes nothing and is not deprecated.

## Sources

- Microsoft Learn: [Private Link networking](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link),
  [reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql),
  [Microsoft Entra authentication](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-concepts),
  [encryption at rest](https://learn.microsoft.com/en-us/azure/postgresql/security/security-data-encryption),
  [backup and restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore).
