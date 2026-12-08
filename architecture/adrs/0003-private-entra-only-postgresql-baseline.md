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

Some choices for a flexible server are hard or impossible to change after
creation, or shape every client. The repository's
[module](../../infra/terraform/modules/data/postgresql-flexible-server/README.md)
fixes or defaults them, so they need a recorded rationale. Nothing has been
deployed.

## Decision drivers

- Private network paths (GR-001) and encryption, TLS and least privilege
  (GR-002).
- Availability and recovery matched to consumer need (PG-REQ-003). Targets are
  inputs the adopting organisation supplies.
- Cost of redundancy and backup (PG-REQ-004).

## Decision

For the flexible server baseline, the repository recommends:

1. A private endpoint with public network access off and no firewall rules.
2. Microsoft Entra authentication only.
3. Zone-redundant high availability for production, where the region and
   capacity allow it. High availability needs the General Purpose or Memory
   Optimized compute tier.
4. Service-managed encryption keys unless a documented requirement calls for
   customer-managed keys. This is decided at creation.
5. Geo-redundant backup decided before creation from the regional recovery
   requirement. It can only be set at creation, and is configurable in Azure
   regions that have a pair. The module default is off, which is not a
   recommendation to leave it off.

These are repository recommendations, not Microsoft requirements. Microsoft
describes [Private Link](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link)
as a recommended alternative to virtual network integration and recommends
[zone redundancy](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql)
for production.

## Alternatives considered

| Option | Benefits | Trade-offs and reason not selected |
| --- | --- | --- |
| Public access with firewall rules | Simple connectivity | Conflicts with GR-001 |
| Virtual network integration | Server addressed inside the network | Private endpoints are not supported on a server while it uses it |
| Password authentication alongside Microsoft Entra | Supports clients and migration tools without token support | Adds secrets to store and rotate; the module has no input for it |
| Same-zone or no high availability | Lower cost, or works where zone redundancy is unavailable | Does not tolerate zone loss; record an exception for production |
| Customer-managed keys | Organisation controls the key | Key loss makes the server inaccessible; not designed here |

## Consequences

### Positive

- No database passwords to manage and no public path.
- Automatic failover across zones where high availability is enabled.

### Negative and risks

- Clients that cannot use Microsoft Entra tokens cannot connect.
- Private DNS and network paths become dependencies for every client and
  operator.
- The standby is billed at the same rate as the primary.
- New zone-redundant high availability is
  [temporarily blocked in several large regions](https://learn.microsoft.com/en-us/azure/postgresql/overview).

## Follow-up

- [ ] Service owner: supply availability, RPO, RTO and regional recovery inputs.
- [ ] Data platform owner: check client and migration tool support for
  Microsoft Entra authentication.
- [ ] Security owner: decide the key requirement and accept or change the
  baseline.
- [ ] Operations owner: rehearse the [restore runbook](../runbooks/postgresql.md).

## Traceability and operations

| Requirement and source | Reference architecture and pattern | Guardrail and lifecycle controls | Deployment, tests and evidence | Owner and operations |
| --- | --- | --- | --- | --- |
| PG-REQ-002, PG-REQ-003; PG-DEC-002, PG-DEC-003 | [Reference architecture](../reference-architectures/data/azure-database-for-postgresql-platform.md); [pattern](../patterns/data/private-postgresql-flexible-server.md), guidance | GR-001, GR-002, GR-003; see [coverage register](../guardrails/coverage.yaml) | Module and single-service root; mock-provider tests only; no Azure evidence | Data platform; [restore runbook](../runbooks/postgresql.md), untested |

## Authority and review

- Decision-makers and authority: adopter inputs.
- Acceptance: outstanding.
- Review: when requirements, product behaviour or the module change.
- Supersession or deprecation: not applicable.

## Assumptions and constraints

- The workload is compatible with flexible server.
- The adopting organisation supplies network, DNS and identity services.
- Behaviour is not verified in Azure.

## Sources

- Microsoft Learn: [Private Link networking](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link),
  [reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql),
  [Microsoft Entra authentication](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-concepts),
  [encryption at rest](https://learn.microsoft.com/en-us/azure/postgresql/security/security-data-encryption),
  [backup and restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore).
