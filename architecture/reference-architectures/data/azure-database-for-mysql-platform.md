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
| Domain | Data, with dependencies on networking, identity, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

## Business need and platform outcome

This design recommends a repeatable managed MySQL database for workload teams. The service is Azure Database for MySQL flexible server. It is a managed
relational database based on MySQL Community Edition, versions 5.7, 8.0 and 8.4
([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).
No business case, baseline, target estate, funding or approval has been
supplied. Nothing here has been deployed or tested, apart from the direct example run on 2026-12-15 noted below.

**What to do next.**

- New platform: read the data loss section, then follow the
  [build order](#build-order).
- Existing 5.7 or 8.0 servers: act on [MY-D1](#my-d1-engine-version-s-req-001)
  now. Standard support for 8.0 ends on 31 January 2027.
- A server has just been deleted: go to
  [data loss](#data-loss-irreversible-choices-and-replacement) now.

## Applicability and boundaries

Consider the service for workloads that need a managed MySQL Community Edition
engine. The
[databases selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
has no MySQL option. Treat this design as an exception candidate that needs
architecture review before use.

This is not a schema, application or migration design. This repository does not
design a MySQL migration path. The
[Database Migration Service](azure-database-migration-service-platform.md)
design only notes MySQL prerequisites and tutorial facts. This design assumes
that enterprise identity, connectivity, DNS, governance and monitoring can be
provided. Their readiness is unverified.

The [shared baseline](selection-platform-common.md) provides S-REQ-001–006
(shared requirements), operating obligations, control gaps and gates.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Applications connect with the MySQL protocol over TLS (Transport Layer Security). Driver versions TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Compute tier, high availability (HA), replica and backup options are candidates. Region, size, retention and recovery needs are inputs the adopting organisation supplies. | Platform, security and consumer roles. Agreement unverified. |
| Expectations | Availability, support hours, recovery point objective (RPO, tolerable data loss), recovery time objective (RTO, tolerable outage) and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | Recommended: the platform team provisions servers and manages network, identity, protection and versions. Consumers own schemas, queries, database grants and recovery acceptance. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs from the shared baseline, not signed
requirements. That baseline's selection source (S-SRC-001) names the analytics
and storage guides, not a database request. The MySQL source is an open item
(MY-OPEN-003). Decisions MY-D1–D7 are local recommendations, not architecture
decision records (ADRs).

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | MY-D1: engine version and interface. | Client compatibility tests not run. Platform and consumer. |
| S-REQ-002 | MY-D2, MY-D3: network, identity and encryption. MY-T1, MY-T3. | Allowed and denied access and TLS tests not run. Security and network. |
| S-REQ-003 | MY-D4, MY-D5, MY-D7: availability, recovery and export. MY-T2. | Failover, restore and import tests absent. Data and service owners. |
| S-REQ-004 | MY-D6: capacity, performance and cost. | Load profile absent. Platform and finance. |
| S-REQ-005 | Operating model. | Runbooks, alerts and support unverified. Operations. |
| S-REQ-006 | Deployment and guardrails. | Candidate pattern, module, example and mock plan tests exist. The example has a direct Azure apply, re-plan and destroy dated 2026-12-15. No automated policy controls. Engineering and security. |

## Data loss, irreversible choices and replacement

Read this before the design detail.

- **Deleting a server deletes its backups.** The backup article says they cannot
  be recovered. It also says a deleted server can be recovered within five days
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
  For design, assume they cannot. Put a management lock on production servers and
  keep an independent copy (MY-D7). Assume the lock covers only Azure resource
  operations and does not stop SQL such as `DROP DATABASE`.
- **If a server has been deleted, act at once.** Start the
  [deleted server restore](https://learn.microsoft.com/azure/mysql/flexible-server/how-to-restore-dropped-server)
  and open a support case, within five days of deletion. The restore works only
  if the backup still exists, and only in the original subscription. The original
  resource group must exist. If it does not, Microsoft recommends creating one
  with the same name first.
- **Backups have limits.** Automated backups cannot be exported, restore only to
  flexible server, and cannot restore a single database or table
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
- **High availability is not a backup.** The standby replicates mistakes such as
  a dropped table
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-database-mysql)).
- **Fixed at creation.** Zone-redundant HA can be enabled only when the server is
  created
  ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)).
  `lower_case_table_names` cannot be changed after initialisation
  ([limitations](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-limitations)).
  Geo-redundant backup is fixed for some servers. See the table in MY-D5.
- **Network placement.** The connectivity mode, public access or virtual network
  integration, cannot be changed. An integrated server cannot move to another
  virtual network or subnet
  ([networking](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-networking)).
- **One-way changes.** A major version upgrade is irreversible
  ([upgrade](https://learn.microsoft.com/azure/mysql/flexible-server/how-to-upgrade)).
  Storage can grow but not shrink
  ([tiers and storage](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-service-tiers-storage)).
- **Terraform can replace a grown server.** With the AzureRM provider, decreasing
  `storage.size_gb` forces a new server
  ([provider documentation](https://github.com/hashicorp/terraform-provider-azurerm/blob/main/website/docs/r/mysql_flexible_server.html.markdown)).
  After storage autogrow, the configured size can be smaller than the real size.
  Raise it to the real size before the next plan. Reject any plan that replaces
  the server. Replacement deletes the server and its backups.
- **Source deletion.** Deleting a source server stops replication, and its
  replicas become standalone writable servers
  ([read replicas](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-read-replicas)).
  Check application connections first to avoid split writes.

Treat any change to a fixed setting as a new server and a data migration. Review
every infrastructure plan for replacement before applying it.

## Platform architecture

### Topology and flows

The diagram follows client connections and shows how the recommended production
design protects its data. Solid arrows show the baseline, dotted arrows show
optional paths. The standby is part of the zone-redundant variant. A read
replica can be in the same or another region.
[Editable diagram source](../../diagrams/mysql-platform-logical.mmd).

```mermaid
flowchart TB
  clients["Application clients"]
  export["Logical export job"]
  archive["Independent export storage"]
  pe["Private endpoint"]
  dns["Private DNS"]
  entra["Microsoft Entra ID"]
  subgraph region["Primary region · Azure Database for MySQL"]
    primary["Primary server"]
    standby["Zone-redundant HA standby"]
    backup["Automated backups"]
  end
  replica["Read replica"]
  replicape["Replica private endpoint"]
  geo["Geo-redundant backup copy"]
  keys["Customer-managed key in Key Vault"]

  clients -->|"Resolve server name"| dns
  clients -.->|"Request Entra token"| entra
  clients -->|"Connect over TLS"| pe
  export -->|"Read over TLS"| pe
  export -->|"Write export"| archive
  pe -->|"Private Link"| primary
  clients -.->|"Read over TLS"| replicape
  replicape -.->|"Private Link"| replica
  primary -->|"Replicate synchronously"| standby
  primary -->|"Back up"| backup
  primary -.->|"Replicate asynchronously"| replica
  backup -.->|"Copy to paired region"| geo
  primary -.->|"Wrap or unwrap data key"| keys
```

Text view: clients connect by server name through a private endpoint. The
primary replicates synchronously to a standby and asynchronously to optional
read replicas, which clients reach through their own private endpoint. Automated
backups may also be geo-redundant (copied to another region). A separate export
job keeps an independent copy. The diagram shows the private endpoint option.
Virtual network integration is the alternative in MY-D2.

Use the fully qualified domain name, not an IP address. The server's IP address
is not guaranteed to stay the same
([networking](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-networking)).

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Flexible server | Database engine, S-REQ-001, 004. | MySQL protocol over TLS. | Platform |
| High availability and replicas | S-REQ-003, 004. | Standby for failover. Replicas for reads or regional recovery. | Platform |
| Identity | S-REQ-002. | Microsoft Entra or MySQL authentication, and database grants. | Identity, platform and consumer |
| Network and DNS | S-REQ-002. | GR-001 and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (Recommended). | Network |
| Backup and export | S-REQ-003. | Automated backups and an independent export destination. | Platform and data owner |
| Monitoring | S-REQ-005. | Azure Monitor metrics, alerts and diagnostic settings. | Monitoring and platform |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies placement and governance scope. | Region and server isolation model unverified. |
| Identity | Identity team provides identities and grants directory permissions. | Administrator group, reviews and emergency access unverified. |
| Networking | Network team provides subnet, routing and DNS. | End-to-end resolution untested. |
| Governance | Governance sets policy and exceptions. Consumers supply classification and cost owner. | Tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing. | Retention and alert routing unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

### MY-D1: engine version (S-REQ-001)

Build new servers on MySQL 8.4, after client compatibility tests.

| Version | Standard support ends | Extended Support ends |
| --- | --- | --- |
| 5.7 | 30 September 2026 (passed) | 31 March 2029 |
| 8.0 | 31 January 2027 | 31 May 2029 |

Servers past standard support are enrolled in Extended Support (paid support for
old versions) automatically. Azure charges per vCore (virtual core) hour
while the server is in the Succeeded state. Stopped servers incur no Extended
Support charge. Include eligible standbys and replicas when estimating cost
([version policy](https://learn.microsoft.com/azure/mysql/concepts-version-policy)).
Do not run production on Innovation Release versions. Each such server is removed
automatically 30 days after creation, and they lack high availability, replicas
and automated backups
([version policy](https://learn.microsoft.com/azure/mysql/concepts-version-policy)).

**Existing servers, act now.**

1. Inventory every 5.7 and 8.0 server, including standbys and replicas.
2. Before 31 January 2027, the service owner either schedules each 8.0 upgrade or
   budgets for Extended Support.
3. Do the same for 5.7, which is already past standard support.

**Upgrade.** A major upgrade needs downtime even with high availability. It
cannot be reversed. Before each production upgrade:

1. Rehearse on a copy and agree a recovery plan. To return to the old version,
   you restore a pre-upgrade backup to a new server.
2. Check schemas with Oracle's MySQL upgrade checker. The portal `Validate`
   feature is in preview for 8.0 to 8.4.
3. Check for Azure Policy with the Modify effect, such as a tag policy. It can
   make the upgrade fail. Update it or temporarily exempt the server.
4. Upgrade each read replica to the target major version before the primary.
   For an HA pair, Azure upgrades the standby and primary in one operation.
5. Take an on-demand backup.

These points come from the
[upgrade guide](https://learn.microsoft.com/azure/mysql/flexible-server/how-to-upgrade).

MyISAM is not a supported storage engine
([limitations](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-limitations)).
Check existing schemas before migration.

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

**Authentication.**

- Prefer Microsoft Entra authentication. New servers use MySQL password
  authentication only by default. Where every client can use Entra, set
  `aad_auth_only` to `ON`
  ([Entra authentication](https://learn.microsoft.com/azure/mysql/security/security-entra-authentication)).
- Entra authentication needs a user-assigned managed identity as the server
  identity. The identity reads Microsoft Graph with `User.Read.All`,
  `GroupMember.Read.All` and `Application.Read.All`. Only a user with at least the
  Privileged Role Administrator role can grant these permissions.
- The alternative is to assign the Directory Readers role to the identity. This
  design prefers the three named permissions, because they state exactly what is
  read. Use the role if your identity team requires it. Plan the approval early.
- Only one Entra administrator can be set per server. It can be a user or a
  group, and every group member is then a server administrator. Use a tightly
  controlled group
  ([Entra authentication](https://learn.microsoft.com/azure/mysql/security/security-entra-authentication)).
- To set up Entra and create database users, follow
  [set up Microsoft Entra authentication](https://learn.microsoft.com/azure/mysql/security/security-how-to-entra).
  Sign in as the Entra administrator and create Entra database users with
  `CREATE AADUSER`. Consumers then own the grants.
- Where a password remains, for the administrator or a client that cannot use
  Entra, record an exception with an owner (GR-002). Generate the password, hold
  it in an approved secret store, restrict access, rotate it and monitor
  sign-ins. Keep it out of code. Protect Terraform state. The AzureRM provider
  offers a write-only `administrator_password_wo` argument
  ([provider documentation](https://github.com/hashicorp/terraform-provider-azurerm/blob/main/website/docs/r/mysql_flexible_server.html.markdown)).
  The minimum provider and Terraform versions are unverified here.

**Encryption in transit.**

- TLS 1.2 and 1.3 are supported, and TLS 1.0 and 1.1 are denied. TLS
  enforcement can be turned off with `require_secure_transport`
  ([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).
  Keep it on and monitor the setting (GR-002).
- Require clients to verify the server certificate and host name, not only to
  encrypt. Plan and test trusted root certificate rotation. Driver option names
  are unverified here.

**Encryption at rest.**

Data at rest is encrypted with service-managed keys by default
([security overview](https://learn.microsoft.com/azure/mysql/security/security-overview)).
Use a customer-managed key only for a documented need. These rules come from the
[customer-managed key](https://learn.microsoft.com/en-us/azure/mysql/security/security-customer-managed-key)
page:

- The key vault must be in the server's region.
- Losing key access makes the server deny all connections within 10 minutes.
- Before adoption, turn on soft delete and purge protection for the vault, and
  set the retention period to 90 days.
- Do not set an expiry date on the key.
- With geo-redundant backup, a replica or restored server needs an identity and a
  key that are in the server's geo-paired region. The identity must have access
  to that key.
- On each replica or restored server, revalidate the key in the data encryption
  settings.

Name owners for key rotation and key recovery (GR-002). Geo-restore and replicas
with this key are untested here. Needs for regions outside the geo-pair are
unverified (MY-OPEN-007). Do not rely on regional recovery with a
customer-managed key until it is verified and tested.

### MY-D4: availability (S-REQ-003)

For production, use General Purpose or Memory-Optimized compute with
zone-redundant HA where the region offers it. Only a subset of regions does
([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).

| Behaviour | Design response |
| --- | --- |
| Burstable does not support high availability ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). It is intended for non-production and does not qualify for 24/7 support or root cause analysis ([tiers and storage](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-service-tiers-storage)). | Keep Burstable out of production. |
| The standby serves no reads or writes, and you pay for compute and storage on both servers. | Budget for both. Use replicas for reads. |
| Failover typically takes 60 to 120 seconds. Primary keys on all tables reduce it ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). | Require primary keys. Test client reconnection. |
| No data loss is expected on zone failover with zone-redundant HA. With local-redundant HA, losing the zone takes out both servers ([reliability](https://learn.microsoft.com/azure/reliability/reliability-database-mysql)). | Use local redundancy only where zone loss is accepted. |
| Zone-redundant storage adds about 5 to 10 per cent latency to writes and commits ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). | Include in load tests. |
| Cascading deletes with foreign keys can cause replication failures ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). | Avoid them on these servers. |
| New HA servers using public access or Private Link, from October 2025, have a dedicated load balancer ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). | Still connect by server name. |

### MY-D5: backup and recovery (S-REQ-003)

The service takes a daily snapshot and backs up transaction logs every five
minutes. Retention defaults to 7 days and can be 1 to 35 days. Backup storage is
locally redundant by default, and zone-redundant for servers with zone-redundant
HA
([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).

**Decide geo-redundant backup before you create the server.** Enable it at
creation if the agreed regional recovery need relies on geo-restore. Check data
residency first, because it copies backups to the paired region. It is supported
for servers in Azure paired regions and doubles the backup storage used.

| Server | Can geo-redundancy change later? |
| --- | --- |
| Created with zone-redundant HA (the production recommendation) | Not through server settings. It can be enabled or disabled only at creation. Disabling HA later leaves backup storage zone-redundant. To get geo-redundancy, restore to a new server with that setting, or create a new server and migrate. |
| Locally redundant backup (for example, no HA) | Local to geo-redundant can be changed after creation. The reliability guide conflicts with this (MY-OPEN-004). With the AzureRM provider, changing `geo_redundant_backup_enabled` forces a new server. Do not make this change with a Terraform apply that replaces the server. |

The table follows the
[backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)
page. Verify the effective redundancy on the deployed server.

The AzureRM replacement rule comes from the
[provider documentation](https://github.com/hashicorp/terraform-provider-azurerm/blob/main/website/docs/r/mysql_flexible_server.html.markdown).
Replacement deletes the server and its backups. If you change redundancy outside
Terraform, set the same value in Terraform before the next plan. Reject any plan
that replaces the server.

- Set retention and geo-redundancy from the agreed RPO.
- Geo-restore can lose up to one hour of data. Point-in-time restore and
  geo-restore both give a server without high availability
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
- Long-term retention through Azure Backup is a paused preview
  ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
  Do not design on it. Use the logical export in MY-D7 for longer retention,
  object-level recovery and deletion cover.

**Regional recovery.** Read replicas run without HA. Promoting one creates a
standalone server with HA disabled. The operator decides when to promote it
and configures HA afterwards
([reliability](https://learn.microsoft.com/azure/reliability/reliability-database-mysql)).
Choose an option and document who decides to fail over.

| Option | Pick when | Data loss and limits |
| --- | --- | --- |
| Cross-region read replica | You need shorter recovery and accept more cost. | Unreplicated changes are lost. Lag is typically at least several minutes and can be much longer. Promotion is irreversible. |
| Geo-restore | A longer recovery is acceptable. | Up to one hour of data. Needs geo-redundant backup. |

Monitor replica lag against the RPO
([reliability](https://learn.microsoft.com/azure/reliability/reliability-database-mysql)).
If the primary region is down, geo-restore to the paired region needs the
geo-redundancy option disabled on the new server
([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).

**Return to the production standard.** A restored server or promoted replica has
no high availability. An eligible standalone server can enable locally redundant
HA in place. The zone-redundant production target needs a new server and data migration
([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)).
The diagram shows the two ways back to HA.

![Restore and replica promotion both return a server without HA. Local HA can be enabled in place on an eligible server. Zone-redundant HA requires migration.](../../diagrams/mysql-recovery-ha.drawio.svg)

Include the migration and client cutover in the recovery time for a
zone-redundant service. [Editable draw.io source](../../diagrams/mysql-recovery-ha.drawio).

Stage 1, return service:

1. For a planned replica cutover, stop writes to the old primary and verify
   the replica has caught up before stopping replication. If the old primary
   is unavailable, record the last known lag and agree how to reconcile
   missing writes. Keep the old primary out of service when it returns.
2. Restore or promote the target. For replica promotion, check that it accepts
   writes before routing clients to it. Complete the checks below.
3. Return service without high availability, only if the data owner accepts that
   risk.

Stage 2, move to a zone-redundant server (offline method):

1. Create a new server with zone-redundant HA. Complete the checks below, but do
   not repoint clients, start the export job or rebuild replicas yet.
2. Stop all writes to the stage 1 server.
3. Export and import the data.
4. Compare the data on both servers, for example row counts and application
   checks.
5. Repoint clients, and keep the old server closed to writes.
6. Start the export job and rebuild any replicas on the new server.

It worked when the data matches, clients connect to the new server and it shows
zone-redundant HA.

Microsoft lists offline methods for this move: Azure Database Migration Service,
`mysqldump`, `mydumper` with `myloader`, and MySQL Workbench. It also lists
online methods that need less downtime and are more complex
([move to a zone-redundant server](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability#migrate-from-an-existing-server-to-a-zone-redundant-server)).
None is tested here. Choose one and time it before production. Count the time and
downtime of both stages against the RTO (MY-OPEN-006).

**What a point-in-time restore keeps.** It keeps compute tier, vCores, storage
size, retention and backup redundancy. It also inherits tags and settings such as
virtual network and firewall. `time_zone` and `event_scheduler` reset to default
values and are not copied
([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)).
Do not assume geo-restore keeps the same settings.

**After any restore or promotion.** Treat the server as new until checked.
Whether the private endpoint, DNS record, alerts, lock and diagnostic settings
carry over is unverified. Before clients connect, check:

- private endpoint and DNS record in place, and public access disabled
- client connection strings repointed to the server name
- Entra administrator, server identity, grants and any customer-managed key
- parameters, including TLS enforcement, `aad_auth_only`, audit logging,
  `time_zone` and `event_scheduler`
- diagnostic settings, alerts, management lock and tags
- backup retention, redundancy, export job and any replicas rebuilt

**Read replicas.** A new replica inherits the source's connectivity method,
parameter settings, administrator and user accounts. Its rules are independent
afterwards
([read replicas](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-read-replicas)).
Configure Entra authentication on each replica with the same steps as the primary
([Entra authentication](https://learn.microsoft.com/azure/mysql/security/security-entra-authentication)).
Give each replica its own private access, DNS record, logging, alerts, lock and
tags. Check its security settings rather than assuming. After promotion, repoint
writers and readers, prevent writes to the old source and rebuild replicas.

### MY-D6: capacity, performance and cost (S-REQ-004)

Profile load before choosing size. Replicas, high availability and retention add
cost.

- Storage ranges from 20 GiB to 16 TiB on Burstable and General Purpose, and up
  to 32 TiB on Memory-Optimized. Minimum IOPS (input and output operations per
  second) is 360 and the maximum depends on compute size. Compute scaling
  restarts the server and takes 60 to 120 seconds
  ([tiers and storage](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-service-tiers-storage)).
- A server with 100 GiB or less becomes read-only when free storage is below
  5 per cent. A larger server becomes read-only when it is below 5 GiB
  ([tiers and storage](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-service-tiers-storage)).
  Alert well before either threshold.
- Storage autogrow is on for high availability servers and cannot be disabled
  ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)).
  Budget and alert for growth, which cannot be reversed. Update Terraform after
  growth, as the data loss section describes.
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
Support, additional or autoscaled IOPS, and backup storage beyond the included
amount (including geo-redundant copies). Also include log ingestion, private
endpoints, and export compute and storage. Prices and reservation terms are
unverified. Set a budget with an alert. The adopting organisation supplies the
amount and the recipient.

### MY-D7: independent logical export (S-REQ-003)

A logical export is a copy of the data taken through the database. This export is
a recommendation this repository has not built or tested. Decide each item before
production.

| Item | Recommendation |
| --- | --- |
| Tool and consistency | The adopter chooses a logical export tool and states how it gets a consistent copy. Prove consistency by import. Tool support is unverified. |
| Runner and network | A scheduled job on compute with private network access and DNS resolution to the server and the destination. |
| Identity | A managed identity with least-privilege database and storage access, where the tool supports it. Otherwise use the password fallback in MY-D3. The export identity can write copies but cannot delete them or change their protection. |
| Schedule and retention | Set from the export RPO and retention the data owner supplies. Changes since the last good export are lost if it is needed. |
| Destination | Storage in a separate subscription or access scope from server operators, with private access and encryption. Require immutability (or an equivalent) and a delete lock on the storage account. Soft delete alone is not enough (see the [Data Lake design](azure-data-lake-storage-gen2-platform.md)). No single identity can remove both the server and the copies. |
| Region and redundancy | Adopter input, set from the regional recovery need. A copy kept only in the server's region may be lost with it. |
| Alerts | Alert on a failed or missed export and on the age of the last good copy. |
| Test | Import on a schedule to an isolated server and time it. |
| Owner and cost | The adopter names the job owner. Include compute, storage and transfer. |

## Security and threat model

Assets include data, credentials, keys, backups, exports and audit logs. A
formal threat model and residual-risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| MY-T1: exposed endpoint or over-privileged login | S-REQ-002, GR-001/002 | Private access, Entra authentication, least-privilege grants, TLS enforced, audit logging. Security and consumer. | Test allowed and denied access. Compromised identities and password fallback remain. |
| MY-T2: deleted or corrupted data | S-REQ-003 | Management lock for the Azure resource, least-privilege grants against destructive SQL, agreed retention and a protected independent export (MY-D7). Data owner and platform. | Test restore, export import and application reconnection. Changes since the last good copy may be lost. |
| MY-T3: misuse of Azure management rights, such as removing the lock, enabling public access, replacing the Entra administrator, changing parameters, turning off audit logging or deleting the server | S-REQ-002, S-REQ-005 | Least-privilege, time-bound Azure roles. Activity log alerts on network, administrator, parameter, lock and diagnostic setting changes. Logs held where server operators cannot change them. Security and platform. | Test that each change raises an alert. A holder of broad rights can still act before anyone responds. |

Removing the Entra administrator disables all Entra sign-ins to the server
([Entra authentication](https://learn.microsoft.com/azure/mysql/security/security-entra-authentication)).

Server logs are disabled by default
([monitoring](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-monitor-mysql)).
For auditing, set `audit_log_enabled` to `ON`, choose event types, and send the
`MySqlAuditLogs` category to an agreed destination
([security overview](https://learn.microsoft.com/azure/mysql/security/security-overview)).
Include `CONNECTION_V2` events, which record failed sign-in attempts
([monitoring](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-monitor-mysql)).

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| S-REQ-001–006 | [MySQL pattern](../../patterns/data/mysql-standard.md) and [example](../../../infra/terraform/examples/mysql/README.md), guidance with mock plans. The example had a direct Azure apply, re-plan and destroy on 2026-12-15, with no client, failover or restore test. | Select this scoped profile and follow the [operations runbook](../../runbooks/mysql-operations.md). Verify client access and recovery separately. |

## Well-Architected Framework and evidence

Platform assessment only, not certification.

| Pillar | Decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | MY-D4, MY-D5, MY-D7 | Standby, replicas and exports add cost. Failover and restore untested. |
| Security | MY-D2, MY-D3 | Private access and Entra add setup dependencies. Access tests missing. |
| Cost Optimization | MY-D1, MY-D6, MY-D7 | Extended Support, standby, replicas and storage growth add spend. |
| Operational Excellence | MY-D1, MY-D5 | [Operating checks](../../runbooks/mysql-operations.md) exist. Upgrade and recovery exercises remain unrun. |
| Performance Efficiency | MY-D4, MY-D6 | No benchmark of concurrency, IO or commit latency. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The shared baseline lifecycle applies.

**Maintenance.** You cannot opt out of scheduled maintenance. These points come
from the
[maintenance](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-maintenance)
page:

- On HA servers, near-zero-downtime maintenance in most cases causes 10 to 30
  seconds of downtime. Every table needs a primary key, and low load helps.
- That figure is not guaranteed. Microsoft does not guarantee less than 60
  seconds, and the worst case is similar to a standalone server.
- No figure is given here for servers without HA, including restored servers and
  promoted replicas. Expect longer.
- You can reschedule a notified event, except on Burstable. The page's note
  refers to a preview stage for rescheduling.
- Do not change, stop or start a server while maintenance runs.

Set a maintenance window and make clients retry. Custom windows cannot be set or
changed on Burstable.

**Monitoring.** Metrics have one-minute frequency and 30 days of history
([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).
Keep longer history elsewhere where needed. Alert on these signals. Metric names
are from the
[monitoring reference](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-monitor-mysql-reference).

| Signal | Source |
| --- | --- |
| Storage and connections | `storage_percent`, `active_connections`, `aborted_connections` |
| Saturation | `cpu_percent`, `memory_percent`, `io_consumption_percent`, and `cpu_credits_remaining` on Burstable non-production |
| Replication and HA | `replication_lag`, `HA_IO_status`, `HA_SQL_status`, `HA_replication_lag` |
| Failover and platform health | Service health and resource health |
| Backup and export | `backup_storage_used`, and export failure or age |
| Security | Failed sign-ins, and the management changes in MY-T3 |
| Customer-managed key | Key access failures in the activity log, because losing access stops connections |

The adopting organisation supplies thresholds and routing.

| Activity | Platform | Consumer |
| --- | --- | --- |
| Onboard | Follow the [build order](#build-order). | Supply version, load, classification and recovery needs. Test client, TLS and permissions. |
| Operate | Monitor health, capacity, backups and cost. Run maintenance and recovery. | Own schema, queries, grants and application alerts. |
| Change | Plan upgrades and scaling. Review plans for replacement. | Test compatibility and approve downtime. |
| Offboard | Follow the steps below. | Data owner authorises retention and disposal. |

Offboard in this order:

1. Stop application writes and revoke application access. Keep the export
   identity's access.
2. Take the final authorised export and prove it imports.
3. Dispose of replicas before the source. Remove each replica's management lock,
   then delete or otherwise dispose of it. If the source goes first, replicas
   become standalone writable servers that keep data and cost money.
4. Stop the export job and revoke the export identity's access. Then remove the
   server's management lock and delete the server.
5. Remove private endpoints and DNS records.
6. Expire export copies when the data owner directs.

## Deployment and guardrails

### Build order

Do these in order. Nothing here has been run.

1. Request the architecture exception, with this design and the agreed needs.
   Done when the decision is recorded. The approver is an adopter input.
2. Decide what is hard to change: zone-redundant HA, geo-redundant backup,
   connectivity mode, `lower_case_table_names` and version. Done when each is
   recorded.
3. Request the server identity and its directory permissions (MY-D3). Done when
   the permissions or role are granted.
4. Prepare the private endpoint subnet, the private DNS zone and any key vault.
   Done when the network and security teams confirm them.
5. Create the server. Done when it shows the HA and backup redundancy you chose.
6. Configure the private endpoint, Entra, parameters, diagnostic settings,
   alerts, management lock, tags and export job. Done when each item in the
   post-restore list in MY-D5 passes.
7. Run the [validation checklist](#validation-checklist).

### Module and controls

Microsoft Learn lists an
[Azure Verified Module for flexible server](https://learn.microsoft.com/azure/templates/microsoft.dbformysql/2024-12-30/flexibleservers).
Its source is
[terraform-azurerm-avm-res-dbformysql-flexibleserver](https://github.com/Azure/terraform-azurerm-avm-res-dbformysql-flexibleserver),
and its Terraform Registry name is
`Azure/avm-res-dbformysql-flexibleserver/azurerm`. Pin an exact version that you
have reviewed. The version is an adopter input. Expect breaking changes while the
module is below 1.0.

The `azurerm` resources are `azurerm_mysql_flexible_server` and
`azurerm_mysql_flexible_database`
([Terraform quickstart](https://learn.microsoft.com/azure/mysql/flexible-server/quickstart-create-terraform)).
The quickstart cites AzureRM provider 3.20.0, so do not copy it as a current
baseline. The [repository module](../../../infra/terraform/modules/data/mysql/README.md) uses direct AzureRM resources with [mock plan assertions](../../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl).
It fixes MySQL 8.4, delegated VNet integration, zone-redundant HA, TLS enforcement and a delete lock.
It sets retention from inputs and leaves geo backup off. The only Azure verification is a
[direct apply, re-plan and destroy on 2026-12-15](../../../infra/tests/azure/mysql/evidence-2026-12-15.md) of the example, not of this exact configuration.

This profile selects the VNet-integration alternative, not the private-endpoint default above.
It uses an ephemeral bootstrap password in a write-only provider field. It does not configure Entra administration or `aad_auth_only`.
Before application access, establish Entra-only operation or record a scoped GR-002 credential fallback with owner, safeguards and expiry.
Verify database grants, audit delivery, alerts and independent recovery through the runbook. Mock plans do not establish those outcomes.

Check each flexible server against the [MySQL standard](../../standards/mysql.md).

| Requirement and guardrail | Coverage | Owner |
| --- | --- | --- |
| S-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | No MySQL Checkov, OPA or Azure Policy control established. Assignment not evidenced. | Network and policy |
| S-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Same gap, including TLS enforcement. | Security and engineering |
| S-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Same gap. | Governance and engineering |

## Promotion gates and acceptance

The gates in the [shared baseline](selection-platform-common.md) apply. Design,
architecture approval, deployable and environment verification are all open,
with no reviewer acceptance.

## Validation checklist

- [ ] Agree requirements, measurable targets, contract and owners.
- [ ] Review boundaries, threat model and residual risk.
- [ ] Confirm region, zone, version and tier support with current sources.
- [ ] Private DNS: from a client network, the server name resolves to a private
      address, and a public connection fails. Include replicas.
- [ ] TLS: a client that verifies the certificate and host name connects. A
      connection without TLS is refused. Include replicas.
- [ ] Authentication: an allowed identity connects and a denied one fails. Where
      `aad_auth_only` is `ON`, a password sign-in fails. Include replicas.
- [ ] Audit: a test sign-in appears in `MySqlAuditLogs` at the destination.
- [ ] Failover: a forced failover completes and clients reconnect by name.
- [ ] Restore and import: point-in-time restore and export import return the
      expected data.
- [ ] Upgrade: a rehearsal on a copy passes application tests.
- [ ] Time a full recovery: restore or promotion, the post-recovery checks,
      client repointing and the move back to a zone-redundant server. It passes
      if within the agreed RTO.
- [ ] Where used, test geo-restore and replicas with the customer-managed key.
- [ ] Establish pattern, module and guardrail evidence.
- [ ] Record separate gate acceptances.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| MY-OPEN-001 | Agree targets and test recovery. | Platform and data owners |
| MY-OPEN-002 | Establish deployment and policy coverage, including module version, inputs and maturity, and built-in Azure Policy definitions. | Engineering and policy owners |
| MY-OPEN-003 | Record the requirement source for this platform. | Repository and platform owners |
| MY-OPEN-004 | Resolve source conflicts: recovery of a deleted server, when geo-redundant backup can be set, and whether automated major version upgrade is supported (limitations article against upgrade article). | Platform and evidence verifier |
| MY-OPEN-005 | Verify SLA percentages, prices, reservation terms, MySQL 8.4 support end dates, the Single Server retirement date and the custom port range. | Platform and evidence verifier |
| MY-OPEN-006 | Choose, test and time the method that moves data back to zone-redundant HA after restore or promotion, with its downtime and cost. Verify what geo-restore keeps, and whether private endpoint, DNS, alerts, lock and diagnostic settings carry over to restored servers and replicas. | Platform and data owners |
| MY-OPEN-007 | Test geo-restore and cross-region replicas with a customer-managed key, and verify needs outside the geo-pair. Verify resource lock scope, client verification options and write-only password version requirements. | Security, engineering and evidence verifier |

## Related artefacts and sources

- [Shared design baseline](selection-platform-common.md)
- [Database Migration Service](azure-database-migration-service-platform.md)
- [ADR catalogue](../../standards/decisions/README.md) and [data patterns](../../patterns/data/README.md)

Product statements rest on the Microsoft Learn and provider pages linked beside
them. The only Azure evidence is a
[direct apply, re-plan and destroy on 2026-12-15](../../../infra/tests/azure/mysql/evidence-2026-12-15.md) of the example. No other test or independent review is evidenced.
