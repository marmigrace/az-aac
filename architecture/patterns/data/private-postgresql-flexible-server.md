---
type: pattern
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private, highly available Azure Database for PostgreSQL flexible server

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. A Terraform module with mock-provider tests exists; nothing is deployed. Control coverage is in the [coverage register](../../standards/all-resources/coverage.yaml) |
| Version | 0.2 |
| Domain | Data |
| Owner | Data platform owner: to be confirmed |
| Last reviewed | 2026-12-08; document and Microsoft Learn sources only |

## Purpose and selection

Provide a recommended service-level baseline for **one** Azure Database for
PostgreSQL flexible server that is reached only through a private endpoint and
has a zone-redundant standby. It is not a complete data platform. See the
[database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
and the
[platform reference architecture](../../reference-architectures/data/azure-database-for-postgresql-platform.md).

The choices below are recommendations of this pattern, recorded in
[ADR-0003](../../standards/decisions/0003-private-entra-only-postgresql-baseline.md). The
adopting organisation decides whether to accept them.

| Requirement and source | Recommended choice | Alternative or trade-off |
| --- | --- | --- |
| Private access, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Private Link-capable network configuration, private endpoint, public access not configured | Virtual network integration is the other private option. Microsoft describes [Private Link](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link) as a recommended alternative to it. Private endpoints aren't supported on a server while it uses virtual network integration. |
| Tolerate loss of a server or availability zone | [Zone-redundant high availability](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql) on General Purpose or Memory Optimized compute | Microsoft recommends zone redundancy for production servers. The standby adds cost and can add commit latency. |
| Encryption and identity, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Keep TLS required, minimum TLS 1.2; Microsoft Entra authentication only; service-managed keys unless a documented need calls for customer-managed keys | No password fallback. The key mode is fixed when the server is created. |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Apply the four required tags | Operators supply approved values. |

### When to use

Use it when the workload is compatible with the managed service, needs private
connectivity and zone resilience, and you can supply networking, DNS,
identity and operations.

### When not to use

| Anti-pattern or unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| Burstable compute | It doesn't support high availability; the module rejects it even when high availability is off | A separate non-highly-available design (none exists here) |
| Treating the standby as a read copy or a backup | It serves no client traffic, and user errors replicate to it | Read replicas for reads; point-in-time restore for user errors |
| Treating zone redundancy as regional recovery | Both servers are in one region | A cross-region design with replicas or geo-redundant backup |
| Enabling public access to fix a connection failure | Breaks GR-001 | Diagnose DNS, routing and network rules |
| A region without zone-redundant support or capacity | The baseline can't be met | A reviewed exception or another region |

### Use cases

Illustrative, none tested: a transactional database for an application in a
connected virtual network; a database reached from on-premises over private
connectivity.

## Logical diagram

**Private PostgreSQL flexible server, logical view.** Maturity: guidance; not
deployed. Version 0.2, 2026-12-08; owner as above.
[Source](../../diagrams/private-postgresql-logical.mmd).

```mermaid
flowchart LR
  subgraph clientnet["Trust boundary: client network (external)"]
    client["External: application and operator clients"]
    dns["External: private DNS zone and resolution"]
  end

  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["In code: private endpoint"]
  end

  subgraph service["Trust boundary: Azure Database for PostgreSQL service, public access disabled"]
    primary["In code: primary server"]
    standby["In code, default: zone-redundant standby"]
    backup["In code: automated backups"]
  end

  identity["External: Microsoft Entra ID"]

  client -->|"resolve server name"| dns
  client -->|"PostgreSQL over TLS"| pe
  pe -->|"Private Link connection"| primary
  client -->|"request token"| identity
  primary -->|"synchronous replication"| standby
  primary -->|"back up"| backup
```

Legend: "In code" marks what the module is designed to configure; nothing is
verified in Azure. "External" means someone else must provide the item.

Text description: clients resolve the server name through external private
DNS, obtain a Microsoft Entra token and connect over TLS through a private
endpoint to the primary server. The primary replicates synchronously to a
standby in another availability zone and is backed up automatically. The
endpoint sits in a subnet; the database service does not. The diagram has not
been visually reviewed against the diagram standard.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Database server | Flexible server, recommended | Serves PostgreSQL connections | Required | Data platform |
| Standby | Zone-redundant high availability, recommended | Takes over on failover | Required | Data platform |
| Private endpoint and DNS | Private endpoint created by the module; private DNS zone and its links external | Private path and name resolution | Required | Network |
| Identity | Microsoft Entra ID, external | Authenticates administrators and clients | Required | Identity |
| Encryption keys | Key Vault or Managed HSM, external | Holds a customer-managed key | Only with customer-managed keys | Security |

## Assumptions, dependencies and constraints

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Region and compute | Operator | New zone-redundant high availability is [temporarily blocked in several large regions](https://learn.microsoft.com/en-us/azure/postgresql/overview). Confirm support and capacity for the chosen region and tier. |
| Private endpoint, routing and network rules | Network owner | [Network policies](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link) are disabled on a subnet by default; enable them where NSGs or routes must apply to the endpoint. Test allowed and denied paths. |
| Private DNS | Network owner | The recommended zone name is `privatelink.postgres.database.azure.com`. Link it, or forward to it, for each client network and test resolution. |
| Identity and database roles | Identity, platform and workload owners | Nominate a [Microsoft Entra administrator](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-concepts), preferably a group, and grant least-privilege database roles. |
| Client compatibility | Workload owner | Test engine version, extensions, drivers, TLS settings, token use and reconnect behaviour. |
| Monitoring and alerting | Operations owner | Signals, thresholds and routing are not designed. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Module and single-service root exist. Maturity stays guidance: no [requirement inheritance](../README.md) is recorded. Nothing is deployed, and control coverage is as the [coverage register](../../standards/all-resources/coverage.yaml) records |
| Terraform component | [`infra/terraform/modules/data/postgresql-flexible-server/`](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md) |
| Version or revision | Wraps the Azure Verified Module `avm-res-dbforpostgresql-flexibleserver` 0.3.0; the module itself is not versioned |
| Preconfigured baseline | In code: tagged private endpoint, public access off, no firewall rules, Microsoft Entra authentication only, required tags, `require_secure_transport` on, minimum TLS 1.2 by default, PostgreSQL 15 or later, zone-redundant high availability by default (can be changed). Encryption uses service-managed keys |

### Deployment entrypoint

| Field | Value |
| --- | --- |
| Root configuration or deployment mechanism | [Single-service root](../../../infra/terraform/examples/postgresql-flexible-server/README.md) |
| Terragrunt orchestration | None exists |
| Prerequisites | Terraform 1.9 or later (below 2.0), AzureRM 4.12 or later (below 5.0) and AzAPI 2.12. Permissions not defined |
| State and migration | Gap: backend, locking, state key and ownership not defined |
| Deployment steps | Gap: the root README covers local validation and tests only; do not deploy from this document |
| Verification evidence | Mock-provider tests exist. No plan or deployment against Azure has been run |

Types and validation are in
[variables.tf](../../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf).
The single-service root exposes the module's production inputs. The module also
requires a private endpoint subnet ID and a private DNS zone ID. `variables.tf`
is authoritative for names, types and validation.

| Input | Type and default | Constraint | Operator reason |
| --- | --- | --- | --- |
| Name, location, resource group, tags | Strings and map; required | GR-003 tag keys | Identify, place and attribute the server |
| PostgreSQL version | String; required | 15 or later; check the [version policy](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-version-policy). PostgreSQL 14 standard support ends 31 January 2027. PostgreSQL 15, the module minimum, ends 11 November 2027. The data platform owner (adopter to appoint) plans the upgrade | Workload compatibility |
| Compute size and storage | String and number; required | Not Burstable | Capacity from load testing |
| Storage autogrow (`storage_autogrow_enabled`) | Boolean; default false | Alert on storage use either way. After growth, raise `storage_mb` to match before the next apply: the module warns that a smaller value replaces the server | Avoid a full server |
| Minimum TLS version (`ssl_min_protocol_version`) | String; default `TLSv1.2` | `TLSv1.2` or `TLSv1.3` | Client support |
| High availability (`high_availability_mode`) | String; default `ZoneRedundant` | `SameZone` or null need a recorded exception for production | Availability target |
| Diagnostics and delete lock (`diagnostic_settings`, `lock`) | Default empty and null (off) | Set both for production (recommendation) | Audit trail and delete protection |
| Primary and standby zones | Not an input of the module | Different zones; can't be changed without recreating the server | Placement |
| Backup retention | Number; default 7 | 7 to 35 days; service default 7 | Recovery requirement |
| Geo-redundant backup | Boolean; default false | Paired regions only; set only at creation | Regional recovery requirement |
| Encryption key mode | Not an input of the module | Set only at creation | Key governance requirement |
| Microsoft Entra administrator | Object; required, principal type defaults to `Group` | User, group, service principal or managed identity | Administrative access |
| Maintenance window (`maintenance_window`) | Object; default null, which keeps Azure's [system-managed schedule](https://learn.microsoft.com/azure/postgresql/configure-maintain/concepts-maintenance) | Day, start hour and minute in UTC | Microsoft says to use a custom schedule for production |

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Zone-redundant baseline | Production with zone support | [Automatic failover, no expected data loss](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql); Microsoft states failover typically takes 60 to 120 seconds | Module default; not deployed or tested |
| Same-zone high availability | Region or capacity can't provide zone redundancy | Protects against server failure, not zone failure | Selectable in the module, as is no high availability; not designed here and needs a reviewed exception |
| Cross-region read replica | Regional recovery requirement | Asynchronous; promotion is manual and a forced promotion can lose data. Replicas have no high availability | Not designed |
| Customer-managed key | Documented key governance requirement | Loss of key access makes the server inaccessible | Not designed |

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | Clients must retry transient failures. [Point-in-time restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore) creates a new server. Recovery targets are a gap. |
| Security | Azure [requires TLS by default and supports TLS 1.2 and 1.3](https://learn.microsoft.com/en-us/azure/postgresql/security/security-tls); the module keeps `require_secure_transport` on. Clients should verify the certificate and host name; Microsoft notes this may not be possible with some private DNS setups. **Do not pin certificates**: trust the root certificate authorities Microsoft lists, because certificates rotate ([TLS](https://learn.microsoft.com/en-us/azure/postgresql/security/security-tls)). |
| Cost Optimization | The [standby is billed at the same rate as the primary](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql); backup storage beyond the included amount and private networking can add cost. No estimate exists. |
| Operational Excellence | For production, set a custom [maintenance window](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-maintenance), as Microsoft says to. The module defaults to the system-managed schedule. Rehearse failover and restore. |
| Performance Efficiency | Synchronous replication can add commit latency. Demand and limits are a gap. |
| Identity | Prefer managed identities. The module turns password authentication off with no input to turn it on; check client compatibility before using it. |
| Network | The module creates the private endpoint and its DNS zone group, not the subnet, DNS zone, zone links or routes. |
| Data | [Encryption at rest is always on](https://learn.microsoft.com/en-us/azure/postgresql/security/security-data-encryption). Microsoft documents a [best-effort restore of a deleted server for 5 days](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/how-to-restore-deleted-server); other Microsoft Learn pages conflict with this. Do not plan recovery around it. **Deleting a server deletes all its backups.** Use a delete lock. Microsoft also lists [backup immutability](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore) as a preview that cannot be reversed; this pattern has not assessed or enabled it. |
| Operations | A [restore runbook](../../runbooks/postgresql.md) exists, untested. Other procedures are open items in the reference architecture. |

## Requirement inheritance

This pattern does not yet record how it meets each line of a resource
standard, so nothing is recorded as inherited, not applicable or excepted.
Recording it is a gap for the data platform owner.

## Guardrail lifecycle mapping

The [guardrail coverage register](../../standards/all-resources/coverage.yaml), entry
`data/postgresql-flexible-server`, records which Checkov, OPA and Azure Policy
controls exist and their gaps. The module's input validation and mock tests are
not guardrail controls.

| Guardrail | Intent for this pattern | Owner |
| --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Private path, public access off | Network and policy |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Encryption, TLS, identity | Security and policy |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Required tags | Governance and policy |

Live assignment, runtime compliance, drift monitoring and exception handling are
not set up. Exceptions follow each guardrail's approval and review
requirements.

## Tests and validation

None of these has been run. These are the recommended tests; the module's
mock-provider tests do not replace them.

| Requirement or control | Test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Private access | Approved networks resolve and connect; public and unapproved paths fail | Not run | Network |
| TLS and identity | Unencrypted and unauthorised connections fail; intended identities connect with certificate verification | Not run | Security |
| High availability | Forced failover in non-production; client reconnects and committed data remains | Not run | Operations and workload |
| Restore | Point-in-time restore to a new server; validate data, access and application | Not run | Data platform and data owner |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | See the [coverage register](../../standards/all-resources/coverage.yaml) | Policy engineer |

## Operations

Operators must define monitoring (including
[high availability health](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql)),
alerting, maintenance, retention, access review and incident ownership.

After a restore, the new server is not highly available. Re-establish high
availability, private endpoints, server parameters, access, alerts and any
read replicas, then redirect clients. See
[post-restore tasks](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)
and the [restore runbook](../../runbooks/postgresql.md). The module cannot
restore a server.

## Known limitations

- No Azure tests or recorded requirement inheritance. The module has not been planned or
  deployed against Azure.
- Region availability, versions, extensions, quotas, limits and cost are not
  assessed.
- Zone redundancy does not protect against a regional outage or data errors.
- Automated backup retention stops at 35 days; long-term retention is not
  designed.

## Related artefacts and sources

- [Platform reference architecture](../../reference-architectures/data/azure-database-for-postgresql-platform.md);
  [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md);
  [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and
  [ADR-0003](../../standards/decisions/0003-private-entra-only-postgresql-baseline.md), both
  Recommended; [restore runbook](../../runbooks/postgresql.md).
- Microsoft Learn, opened 2026-12-08:
  [reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql),
  [Private Link networking](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link),
  [TLS](https://learn.microsoft.com/en-us/azure/postgresql/security/security-tls),
  [encryption at rest](https://learn.microsoft.com/en-us/azure/postgresql/security/security-data-encryption),
  [Microsoft Entra authentication](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-concepts),
  [backup and restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore),
  [service overview and region limits](https://learn.microsoft.com/en-us/azure/postgresql/overview),
  [version policy](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-version-policy).
  Behaviour has not been verified in an Azure environment.
