---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Database for MySQL flexible server platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.2 |
| Domain | Data; dependencies on networking, identity, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

A repeatable managed MySQL capability is recommended for workload teams. The
service is a managed relational database based on MySQL Community Edition,
versions 5.7, 8.0 and 8.4
([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).
No business case, baseline, target estate, funding or approval has been
supplied.

## Applicability and boundaries

Consider the service for workloads that need a managed MySQL Community Edition
engine. The
[databases selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
has no MySQL option. Treat this design as an exception candidate that needs
architecture review before use. This is not a schema, application or migration
design. This repository does not design a MySQL migration path; the
[Database Migration Service](azure-database-migration-service-platform.md)
design only notes a MySQL offline-mode prerequisite. Assume enterprise identity, connectivity, DNS, governance and monitoring can be
provided; their readiness is unverified.

The [shared baseline](selection-platform-common.md) provides S-REQ-001–006,
operating obligations, control gaps and gates.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Applications connect with the MySQL protocol over TLS. Driver versions TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Compute tier, high availability, replica and backup options are candidates. Region, size, retention and recovery needs are inputs the adopting organisation supplies. | Platform, security and consumer roles; agreement unverified. |
| Expectations | Availability, support hours, RPO, RTO and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | Platform recommends server provisioning, network, identity, protection and version management; consumers own schemas, queries, database grants and recovery acceptance. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs from the shared baseline, not signed
requirements. That baseline's selection source (S-SRC-001) names the analytics
and storage guides, not a database request; the MySQL source is an open item
(MY-OPEN-003). Decisions MY-D1–D7 are local recommendations, not ADRs.

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | MY-D1: engine version and interface. | Client compatibility tests not run; platform and consumer. |
| S-REQ-002 | MY-D2, MY-D3: network, identity and encryption; MY-T1. | Allowed and denied access and TLS tests not run; security and network. |
| S-REQ-003 | MY-D4, MY-D5, MY-D7: availability, recovery and export; MY-T2. | Failover, restore and import tests absent; data and service owners. |
| S-REQ-004 | MY-D6: capacity, performance and cost. | Load profile absent; platform and finance. |
| S-REQ-005 | Operating model. | Runbooks, alerts and support unverified; operations. |
| S-REQ-006 | Deployment and guardrails. | No implementation or control evidence; engineering and security. |

## Data loss, irreversible choices and replacement

Read this before the design detail.

- **Deleting a server deletes its backups.** The backup article says they cannot
  be recovered, and also says a deleted server can be recovered within five days
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
  Assume they cannot, put a management lock on production servers and keep an
  independent copy (MY-D7). Assume the lock covers only Azure resource
  operations and does not stop SQL such as `DROP DATABASE`.
- **Backups have limits.** Automated backups cannot be exported, restore only to
  flexible server, and cannot restore a single database or table
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
- **High availability is not a backup.** The standby replicates mistakes such as
  a dropped table
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-database-mysql)).
- **Fixed at creation.** Zone-redundant high availability can be enabled only
  when the server is created
  ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)).
  On such a server, geo-redundant backup can be changed only at creation
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
  `lower_case_table_names` cannot be changed after initialisation
  ([limitations](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-limitations)).
- **Network placement.** The connectivity mode, public access or virtual network
  integration, cannot be changed. An integrated server cannot move to another
  virtual network or subnet
  ([networking](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-networking)).
- **One-way changes.** A major version upgrade is irreversible
  ([upgrade](https://learn.microsoft.com/azure/mysql/flexible-server/how-to-upgrade)).
  Storage can grow but not shrink
  ([tiers and storage](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-service-tiers-storage)).
- **Source deletion.** Deleting a source server stops replication, and its
  replicas become standalone writable servers
  ([read replicas](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-read-replicas)).
  Check application connections first to avoid split writes.

Treat any change to a fixed setting as a new server and a data migration. Review
every infrastructure plan for replacement before applying it.

## Platform architecture

### Topology and flows

Logical view, version 0.2, 2026-12-08, guidance maturity, owner unverified. It
answers how clients reach the server and where its copies are. Editable source:
[mysql-platform-logical.mmd](../../diagrams/mysql-platform-logical.mmd). Solid
arrows are primary flows; dotted arrows are supporting or optional flows. The
diagram has not been rendered or visually inspected, and shows no deployed
component.

```mermaid
flowchart LR
  clients["External: application clients"]
  operators["External: operators and deployment pipeline"]
  entra["External: Microsoft Entra ID"]
  pe["Recommended: private endpoint and private DNS"]
  subgraph region["Primary region: flexible server service boundary"]
    primary["Recommended: primary server"]
    standby["Recommended for production: zone-redundant HA standby"]
    backup["Automated backups"]
  end
  replica["Optional: read replica, same or another region"]
  replicape["Recommended: replica private endpoint and private DNS"]
  geo["Optional: geo-redundant backup copy"]
  export["Recommended: independent logical export"]
  keys["Optional: customer-managed key in Key Vault"]
  logs["External: Azure Monitor and alerts"]

  clients -->|"MySQL over TLS, by server name"| pe
  pe -->|"private connection"| primary
  clients -.->|"optional read traffic over TLS"| replicape
  replicape -.->|"private connection"| replica
  operators -->|"manage server configuration"| region
  entra -.->|"authentication"| primary
  primary -->|"synchronous replication"| standby
  primary -->|"snapshots and transaction logs"| backup
  primary -.->|"asynchronous replication"| replica
  backup -.->|"geo-replication"| geo
  primary -.->|"scheduled export job"| export
  keys -.->|"data encryption key"| primary
  primary -.->|"metrics and resource logs"| logs
```

Text view: clients connect by server name through a private endpoint. The
primary replicates synchronously to a standby and asynchronously to optional
read replicas, which clients reach through their own private endpoint. Automated
backups may also be geo-redundant. A separate export job keeps an independent
copy. The diagram shows the private endpoint option;
virtual network integration is the alternative in MY-D2.

Use the fully qualified domain name, not an IP address: the server's IP address
is not guaranteed to stay the same
([networking](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-networking)).

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Flexible server | Database engine, S-REQ-001, 004. | MySQL protocol over TLS. | Platform |
| High availability and replicas | S-REQ-003, 004. | Standby for failover; replicas for reads or regional recovery. | Platform |
| Identity | S-REQ-002. | Microsoft Entra or MySQL authentication; database grants. | Identity, platform and consumer |
| Network and DNS | S-REQ-002. | GR-001; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) (Recommended). | Network |
| Backup and export | S-REQ-003. | Automated backups and an independent export destination. | Platform and data owner |
| Monitoring | S-REQ-005. | Azure Monitor metrics, alerts and diagnostic settings. | Monitoring and platform |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies placement and governance scope. | Region and server isolation model unverified. |
| Identity | Identity team provides identities and grants directory permissions. | Administrator group, reviews and emergency access unverified. |
| Networking | Network team provides subnet, routing and DNS. | End-to-end resolution untested. |
| Governance | Governance sets policy and exceptions; consumers supply classification and cost owner. | Tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing. | Retention and alert routing unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

### MY-D1: engine version (S-REQ-001)

Build new servers on MySQL 8.4, after client compatibility tests.

| Version | Standard support ends | Extended Support ends |
| --- | --- | --- |
| 5.7 | 30 September 2026 (passed) | 31 March 2029 |
| 8.0 | 31 January 2027 | 31 May 2029 |

Servers past standard support are enrolled in Extended Support automatically and
charged for it, per vCore hour, so standbys and replicas add cost
([version policy](https://learn.microsoft.com/azure/mysql/concepts-version-policy)).
Do not run production on Innovation Release versions: each server is removed
automatically 30 days after creation, and they lack high availability, replicas
and automated backups
([version policy](https://learn.microsoft.com/azure/mysql/concepts-version-policy)).

A major upgrade needs downtime even with high availability. Upgrade older read
replicas before the primary
([upgrade](https://learn.microsoft.com/azure/mysql/flexible-server/how-to-upgrade)).
Rehearse on a copy and agree a recovery plan, because the upgrade cannot be
reversed.

**Existing servers, act now.** Inventory every 5.7 and 8.0 server, including
standbys and replicas. Before 31 January 2027, the service owner either
schedules each 8.0 upgrade or budgets for Extended Support. Do the same for 5.7,
which is already past standard support.

MyISAM is not a supported storage engine
([limitations](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-limitations));
check existing schemas before migration.

### MY-D2: network (S-REQ-002)

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Public access mode with private endpoint, public access disabled | Private endpoints can be added or removed, and public access disabled, in this mode ([networking](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-networking)). | Recommended default (GR-001). |
| Virtual network integration | The mode, virtual network and subnet are fixed ([networking](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-networking)). | Use where that placement suits the long-term design. |
| Public access enabled | Reachable over a public path. | Needs an approved GR-001 exception. |

The private endpoint subresource is `mysqlServer` and the DNS zone is
`privatelink.mysql.database.azure.com`
([private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)).

### MY-D3: identity and encryption (S-REQ-002)

- Prefer Microsoft Entra authentication. New servers use MySQL password
  authentication only by default. Where every client can use Entra, set
  `aad_auth_only` to `ON`
  ([Entra authentication](https://learn.microsoft.com/azure/mysql/security/security-entra-authentication)).
- Entra authentication needs a user-assigned managed identity as the server
  identity. Its Microsoft Graph permissions can be granted only by a user with
  at least the Privileged Role Administrator role. As an alternative, assign the
  Directory Readers role to that identity. Plan the approval early.
- Only one Entra administrator can be set per server. It can be a user or a
  group, and every group member is then a server administrator. Use a tightly
  controlled group
  ([Entra authentication](https://learn.microsoft.com/azure/mysql/security/security-entra-authentication)).
- Where a password remains, for the administrator or a client that cannot use
  Entra, record an exception with an owner (GR-002). Generate the password, hold
  it in an approved secret store, restrict access, rotate it and monitor
  sign-ins. Keep it out of code. Protect Terraform state, or use write-only
  password arguments where the chosen provider supports them (unverified here).
- TLS 1.2 and 1.3 are supported, and TLS 1.0 and 1.1 are denied. TLS
  enforcement can be turned off with `require_secure_transport`
  ([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).
  Keep it on and monitor the setting (GR-002).
- Require clients to verify the server certificate and host name, not only to
  encrypt. Plan and test trusted root certificate rotation. Driver option names
  are unverified here.
- Data at rest is encrypted with service-managed keys by default
  ([security overview](https://learn.microsoft.com/azure/mysql/security/security-overview)).
  Use a customer-managed key only for a documented need. Its key vault must be
  in the server's region, and losing key access makes the server deny all
  connections within 10 minutes
  ([customer-managed key](https://learn.microsoft.com/azure/mysql/flexible-server/security-customer-managed-key)).
- Before adopting a customer-managed key, turn on soft delete and purge
  protection for the vault. Name owners for rotation, expiry alerts and key
  recovery (GR-002).
- What geo-redundant backup, geo-restore and cross-region replicas need for keys
  and identity in the other region is unverified (MY-OPEN-007). Do not rely on
  regional recovery with a customer-managed key until it is verified and tested.

### MY-D4: availability (S-REQ-003)

For production, use General Purpose or Memory-Optimized compute with
zone-redundant high availability where the region offers it. Only a subset of
regions does
([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).

| Behaviour | Design response |
| --- | --- |
| Burstable does not support high availability ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). It is intended for non-production and does not qualify for 24/7 support or root cause analysis ([tiers and storage](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-service-tiers-storage)). | Keep Burstable out of production. |
| The standby serves no reads or writes, and you pay for compute and storage on both servers. | Budget for both; use replicas for reads. |
| Failover typically takes 60 to 120 seconds; primary keys on all tables reduce it ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). | Require primary keys; test client reconnection. |
| No data loss is expected on zone failover with zone-redundant high availability. With local-redundant high availability, losing the zone takes out both servers ([reliability](https://learn.microsoft.com/azure/reliability/reliability-database-mysql)). | Use local redundancy only where zone loss is accepted. |
| Zone-redundant storage adds about 5 to 10 per cent latency to writes and commits ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). | Include in load tests. |
| Cascading deletes with foreign keys can cause replication failures ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). | Avoid them on these servers. |
| New high availability servers using public access or Private Link, from October 2025, have a dedicated load balancer ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). | Still connect by server name. |

### MY-D5: backup and recovery (S-REQ-003)

The service takes a daily snapshot and backs up transaction logs every five
minutes. Retention defaults to 7 days and can be 1 to 35 days. Backup storage is
locally redundant by default, and zone-redundant for servers with zone-redundant
high availability. Locally redundant storage can be moved to geo-redundant after
creation, subject to the creation-time limit above
([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).

- Set retention and geo-redundancy from agreed RPO, and verify the effective
  redundancy on the deployed server.
- Geo-restore can lose up to one hour of data. Point-in-time restore and
  geo-restore both give a server without high availability
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
- Long-term retention through Azure Backup is a paused preview
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
  Do not design on it. Use the logical export in MY-D7 for longer retention,
  object-level recovery and deletion cover.

**Regional recovery.** Read replicas cannot have high availability, even after
promotion, and Azure never fails over to them automatically
([reliability](https://learn.microsoft.com/azure/reliability/reliability-database-mysql)).
Choose between a replica (shorter recovery, more cost) and geo-restore, and
document who decides to fail over.

**Return to the production standard.** A restored server has no high
availability, and zone-redundant high availability can be enabled only at server
creation (both cited above). Plan on the basis that a restored server or
promoted replica cannot be given it in place. The recovery runbook has two
stages:

1. Restore or promote, and return service on that server without high
   availability, if the data owner accepts that risk.
2. Create a new zone-redundant server, move the data to it and repoint clients.

Count the time and downtime of both stages against the RTO (MY-OPEN-006).

**After any restore or promotion.** Treat the server as new until checked.
Assume the name and settings may differ; what is copied is unverified. Before
clients connect:

- private endpoint and DNS record in place, and public access disabled;
- client connection strings repointed to the server name;
- Entra administrator, server identity, grants and any customer-managed key;
- parameters, including TLS enforcement, `aad_auth_only` and audit logging;
- diagnostic settings, alerts, management lock and tags; and
- backup retention, redundancy, export job and any replicas rebuilt.

**Read replicas.** Give each replica its own private access, DNS record,
security settings, logging, alerts and tags. Verify what it inherits from the
source rather than assuming. After promotion, repoint writers and readers,
prevent writes to the old source and rebuild replicas.

### MY-D6: capacity, performance and cost (S-REQ-004)

Profile load before choosing size. Replicas, high availability and retention add
cost.

- Storage ranges from 20 GiB to 16 TiB on Burstable and General Purpose, and up
  to 32 TiB on Memory-Optimized. Minimum IOPS is 360 and the maximum depends on
  compute size. Compute scaling restarts the server and takes 60 to 120 seconds
  ([tiers and storage](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-service-tiers-storage)).
- A server with 100 GiB or less becomes read-only when free storage is below
  5 per cent; a larger server when it is below 5 GiB
  ([tiers and storage](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-service-tiers-storage)).
  Alert well before either threshold.
- Storage autogrow is on for high availability servers and cannot be disabled
  ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)).
  Budget and alert for growth, which cannot be reversed.
- Limits for parameters such as `max_connections` depend on compute tier and
  size
  ([limitations](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-limitations)).
- A source can have up to 10 read replicas, optionally in other regions
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-database-mysql)).
  Replicas need General Purpose or Memory-Optimized
  ([read replicas](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-read-replicas))
  and are updated asynchronously
  ([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).
  Test for stale reads.
- Backup storage up to the provisioned storage size is included at no extra cost
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
- Compute billing stops while a server is stopped
  ([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)),
  but it restarts automatically after 30 days
  ([servers](https://learn.microsoft.com/azure/mysql/flexible-server/concept-servers)).
  Stop and start are not supported on sources or replicas in a replica
  configuration
  ([limitations](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-limitations)).

Premium SSD v2 storage is in public preview
([what's new](https://learn.microsoft.com/azure/mysql/whats-new/whats-new-2026)).
Do not use it for production.

**Cost items.** Include standby and replica compute and storage, Extended
Support, additional or autoscaled IOPS, backup storage beyond the included
amount (including geo-redundant copies), log ingestion, private endpoints, and
export compute and storage. Prices and reservation terms are unverified. Set a
budget with an alert; the adopting organisation supplies the amount and the
recipient.

### MY-D7: independent logical export (S-REQ-003)

The export is a recommendation this repository has not built or tested. Decide
each item before production.

| Item | Recommendation |
| --- | --- |
| Tool and consistency | The adopter chooses a logical export tool and states how it gets a consistent copy. Prove consistency by import. Tool support is unverified. |
| Runner and network | A scheduled job on compute with private network access and DNS resolution to the server and the destination. |
| Identity | A managed identity with least-privilege database and storage access, where the tool supports it. Otherwise use the password fallback in MY-D3. |
| Schedule and retention | Set from the export RPO and retention the data owner supplies. Changes since the last good export are lost if it is needed. |
| Destination | Storage in a separate access scope from server operators, with private access, encryption, and immutability or soft delete so one identity cannot remove server and copies. |
| Alerts | Alert on a failed or missed export and on the age of the last good copy. |
| Test | Import on a schedule to an isolated server and time it. |
| Owner and cost | The adopter names the job owner; include compute, storage and transfer. |

## Security and threat model

Assets include data, credentials, keys, backups, exports and audit logs. A
formal threat model and residual-risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| MY-T1: exposed endpoint or over-privileged login | S-REQ-002; GR-001/002 | Private access, Entra authentication, least-privilege grants, TLS enforced, audit logging; security and consumer. | Test allowed and denied access. Compromised identities and password fallback remain. |
| MY-T2: deleted or corrupted data | S-REQ-003 | Management lock for the Azure resource, least-privilege grants against destructive SQL, agreed retention and a protected independent export (MY-D7); data owner and platform. | Test restore, export import and application reconnection. Changes since the last good copy may be lost. |

Server logs are disabled by default
([monitoring](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-monitor-mysql)).
For auditing, set `audit_log_enabled` to `ON`, choose event types, and send the
`MySqlAuditLogs` category to an agreed destination
([security overview](https://learn.microsoft.com/azure/mysql/security/security-overview)).

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| S-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable for MySQL. | Engineering and architecture owners to define and verify one. |

## Well-Architected Framework and evidence

Platform assessment only, not certification.

| Pillar | Decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | MY-D4, MY-D5, MY-D7 | Standby, replicas and exports add cost; failover and restore untested. |
| Security | MY-D2, MY-D3 | Private access and Entra add setup dependencies; access tests missing. |
| Cost Optimization | MY-D1, MY-D6, MY-D7 | Extended Support, standby, replicas and storage growth add spend. |
| Operational Excellence | MY-D1, MY-D5 | Upgrade and recovery runbooks missing. |
| Performance Efficiency | MY-D4, MY-D6 | No benchmark of concurrency, IO or commit latency. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The shared baseline lifecycle applies.

**Maintenance and monitoring.** Scheduled maintenance cannot be opted out of
and usually causes 10 to 30 seconds of downtime
([maintenance](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-maintenance)).
Set a window and make clients retry. Metrics have one-minute frequency and 30
days of history
([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).
Alert on:

- storage, connections, availability and replication lag;
- CPU, memory and IO saturation, and CPU credits on Burstable non-production;
- high availability and failover state, service health and resource health;
- backup storage growth and export failure or age; and
- customer-managed key access, because losing it stops connections.

Confirm which signals the service exposes. The adopting organisation supplies
thresholds and routing. Keep longer history elsewhere where needed.

| Activity | Platform | Consumer |
| --- | --- | --- |
| Onboard | Create server, network, identity, protection and alerts. | Supply version, load, classification and recovery needs; test client, TLS and permissions. |
| Operate | Monitor health, capacity, backups and cost; run maintenance and recovery. | Own schema, queries, grants and application alerts. |
| Change | Plan upgrades and scaling; review plans for replacement. | Test compatibility and approve downtime. |
| Offboard | Revoke access; delete the server only after an authorised export. | Data owner authorises retention and disposal. |

## Deployment and guardrails

Microsoft Learn lists an
[Azure Verified Module for flexible server](https://learn.microsoft.com/azure/templates/microsoft.dbformysql/2024-12-30/flexibleservers).
The `azurerm` resources are `azurerm_mysql_flexible_server` and
`azurerm_mysql_flexible_database`
([Terraform quickstart](https://learn.microsoft.com/azure/mysql/flexible-server/quickstart-create-terraform)).
The quickstart cites AzureRM provider 3.20.0, so do not copy it as a current
baseline. This repository does not implement or test the module or resources.

| Requirement and guardrail | Coverage | Owner |
| --- | --- | --- |
| S-REQ-002; [GR-001](../../guardrails/GR-001-network-isolation.md) | No MySQL Checkov, OPA or Azure Policy control established; assignment not evidenced. | Network and policy |
| S-REQ-002; [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Same gap, including TLS enforcement. | Security and engineering |
| S-REQ-004; [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Same gap. | Governance and engineering |

## Promotion gates and acceptance

The gates in the [shared baseline](selection-platform-common.md) apply. Design,
architecture approval, deployable and environment verification are all open,
with no reviewer acceptance.

## Validation checklist

- [ ] Agree requirements, measurable targets, contract and owners.
- [ ] Review boundaries, threat model and residual risk.
- [ ] Confirm region, zone, version and tier support with current sources.
- [ ] Test private DNS, TLS with certificate verification, authentication and
      denied access, including on replicas.
- [ ] Test forced failover, point-in-time restore, export import and upgrade.
- [ ] Time a full recovery: restore or promotion, the post-recovery checks,
      client repointing and the move back to a zone-redundant server.
- [ ] Where used, test geo-restore and replicas with the customer-managed key.
- [ ] Establish pattern, module and guardrail evidence.
- [ ] Record separate gate acceptances.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| MY-OPEN-001 | Agree targets and test recovery. | Platform and data owners |
| MY-OPEN-002 | Establish deployment and policy coverage, including module version, inputs and maturity, and built-in Azure Policy definitions. | Engineering and policy owners |
| MY-OPEN-003 | Record the requirement source for this platform. | Repository and platform owners |
| MY-OPEN-004 | Resolve source conflicts: recovery of a deleted server; when geo-redundant backup can be set; and whether automated major version upgrade is supported (limitations article against upgrade article). | Platform and evidence verifier |
| MY-OPEN-005 | Verify SLA percentages, prices, reservation terms, MySQL 8.4 support end dates, the Single Server retirement date and the custom port range. | Platform and evidence verifier |
| MY-OPEN-006 | Establish the path back to zone-redundant high availability after restore or promotion, with its downtime and cost, and what a restored server or replica keeps. | Platform and data owners |
| MY-OPEN-007 | Verify customer-managed key and identity needs for geo-restore and cross-region replicas, resource lock scope, client verification options and Terraform write-only password support. | Security, engineering and evidence verifier |

## Related artefacts and sources

- [Shared design baseline](selection-platform-common.md)
- [Database Migration Service](azure-database-migration-service-platform.md)
- [ADR catalogue](../../adrs/README.md) and [data patterns](../../patterns/data/README.md)

Product statements rest on the Microsoft Learn pages linked beside them. No
Azure deployment, test or independent review is evidenced.
