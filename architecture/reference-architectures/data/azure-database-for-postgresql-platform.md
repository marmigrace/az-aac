---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Database for PostgreSQL platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity and version | Guidance, 0.2 |
| Domain | Data. Depends on networking, security, management and governance |
| Owner | Platform service owner: adopter input |
| Last reviewed | Initial review on 8 December 2026. [One test kit run passed in Australia East](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md) after two attempts failed before apply in East US. The run did not prove recovery. |

This is a design for a shared Azure Database for PostgreSQL flexible server
service. It is for a platform team that offers PostgreSQL to several workload
teams. If you need one server only, start with the
[private PostgreSQL pattern](../../patterns/data/private-postgresql-flexible-server.md).
"Adopter input" marks a value your organisation supplies.

Do this next:

1. Read [data loss and irreversible choices](#data-loss-and-irreversible-choices).
2. Record the [tenancy decision](#required-decision-tenancy).
3. Decide geo-redundant backup and the encryption key mode before you create a
   server (PG-DEC-003).
4. Check the [PostgreSQL standard](../../standards/postgresql.md). A server you
   provision must meet each line, or have an approved exception.
5. Follow the [deployment order](#deployment-and-guardrails).

## Data loss and irreversible choices

**Warning: deleting a server also deletes its backups.** The
[backup page](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)
says they cannot be recovered. The same page also says you can restore a
deleted server. A
[deleted server page](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/how-to-restore-deleted-server)
limits this to 5 days. These statements conflict. Do not plan recovery around the 5 days. If a server is already
deleted, act at once and follow the
[restore runbook](../../runbooks/postgresql.md#deleted-server).

**Warning: replacing a server deletes its data.** Treat its backups as lost
too, as for any deletion.

- Before you delete or replace a server, take a copy that does not depend on the
  server. Confirm that you can read it.
- Review every Terraform plan. Reject any plan that replaces the server.
- If storage autogrow has grown the disk, raise `storage_mb` to the current size
  before you apply. Discard the old plan, refresh the plan against Azure and
  stop if it still proposes a replacement. A smaller value
  [replaces the server](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md#before-you-turn-on-storage-autogrow).
- Never change `name` in an existing root or state to point at another server.
  Terraform could replace or destroy the original.
- The delete lock (`lock`) is off by default. The standard requires a
  CanNotDelete lock on a production server (PG-STD-007).

Decide these before you create the server:

| Setting | Default | After creation |
| --- | --- | --- |
| Geo-redundant backup | Off | Cannot be changed |
| Encryption key mode | Service-managed. The module has no input for customer-managed keys | Cannot be changed |
| Primary and standby availability zones | The module has no input | Primary and standby roles can reverse on failover. Azure supports configuring a standby zone when enabling HA on an existing server. Check the supported transition and Terraform plan rather than assuming replacement is necessary. See [configure HA](https://learn.microsoft.com/en-us/azure/postgresql/high-availability/how-to-configure-high-availability). |

[Backup immutability](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)
is in **preview**. Microsoft says it keeps backups for the retention period,
even if you delete the server. You enable it only at creation and cannot disable
it. You cannot reduce retention, and can increase it only up to three times. It
does not support elastic clusters. Our recommendation is not to rely on it for
production while it is in preview. This design has not assessed or enabled it.

## Problem

Several workload teams need managed PostgreSQL with private access, defined
protection and a clear operating owner. Without a shared service boundary, each
team chooses its own access, recovery and cost arrangements.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| A reusable managed PostgreSQL service for more than one workload team | PG-SRC-001 | Design assumption |
| Private network paths, encryption, least privilege and cost tags | PG-SRC-003 | Repository guardrails |
| Availability and recovery matched to each consumer's need | PG-SRC-001/004 | Targets are adopter inputs |

## Benefits

These are expected, not measured:

- consistent private access and Microsoft Entra authentication
- one place to agree protection and operations
- visible cost ownership.

The adopting organisation names the owner of each measure.

## Scope

### Applicability

Consider Azure Database for PostgreSQL flexible server when its supported
versions, extensions, clients and vendor requirements fit the consumer. A
consumer is a workload team that uses the service. Verify each combination
before onboarding. Compare alternatives with the
[database selection guide](../../tech-select-guide/technology-selection-guide-databases.md).

### Inclusions

The managed server boundary: provisioning, private access, identity,
protection, monitoring duties and the consumer lifecycle.

### Exclusions

Self-managed PostgreSQL, workload schema, queries and application architecture.
Consumers own their data and validate workload recovery. Identity, network,
Domain Name System (DNS), landing-zone and monitoring services are external
dependencies.

### Backlog

| Backlog item | Related IDs | Owner and priority |
| --- | --- | --- |
| Cross-region recovery design | PG-REQ-003 | Data platform, adopter input |
| Customer-managed key design | PG-REQ-002 | Security, adopter input |
| Sizing, connection pooling and load test method | PG-REQ-004 | Data platform, adopter input |
| Requirement register for the PostgreSQL slice | PG-REQ-006 | Solution architect, adopter input |

### Platform service contract

RPO is the recovery point objective: how much data you can lose. RTO is the
recovery time objective: how long recovery can take.

| Element | Scope or required input | Owner |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request a server or database and access. Intake format, eligibility, client versions and support hours are adopter inputs. | Platform and consumer |
| Variants and prerequisites | One built baseline (below). Consumers provide compatibility, classification, isolation, region, usage and recovery needs. | Platform, consumer, network, security |
| Authentication limit | Microsoft Entra authentication only. The module has no input for password authentication. A client or migration tool that cannot use Microsoft Entra tokens cannot use this baseline. | Platform and consumer |
| Service expectations | Availability, RPO, RTO, retention, capacity, cost and onboarding lead time are adopter inputs. See the requirement targets. | Service and business owners |
| Ownership and boundaries | Platform configures and operates the server. Consumer owns data, database permissions and application tests. Shared-service teams run dependencies. Microsoft provides the Azure service. | Escalation path: adopter input |

### Required decision: tenancy

Do not offer the service as shared until this is recorded. The module builds
one server and no databases, so every option needs work outside the module.

| Tenancy option | Isolation and trade-off | Grant method to define | Cost allocation to define |
| --- | --- | --- | --- |
| One server per consumer | Separate compute, parameters, restore point and network endpoint. Highest cost and most servers to operate. | Microsoft Entra group per server role. The platform keeps the server administrator group. | Server cost goes to the consumer through the tags in [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). |
| One server, one database per consumer | Consumers share compute, storage, connections, parameters, maintenance and restore. Contention and wider impact of failure. | Microsoft Entra groups mapped to database roles per database. Revoke default cross-database access and test denial. | Server tags cannot split cost between databases. Agree an apportionment key, such as an equal share or measured usage, and who pays unused capacity. |
| One database, one schema per consumer | Weakest isolation. Depends entirely on database permissions. | Role per schema, with tested denial. | As above. |

Use a separate server when consumers need independent recovery, incompatible
maintenance windows or different security boundaries. Otherwise, size the
shared server for concurrent peaks. Compare connection demand, CPU, memory,
input/output operations per second (IOPS) and latency under load. Include
capacity for maintenance and failover. Separate workloads if one can exhaust
another's connection or storage budget. Compare the extra server cost with
the time needed to recover one consumer from a shared restore.

**Inputs the adopting organisation supplies:** the option per environment and
data classification, who approves grants, the review interval, and the cost
allocation method. A shared server restores as a whole to a new server, so
recovering one consumer's data needs an extra copy step.

To onboard a consumer with its own database, use these steps. They are not
tested here. The sources are
[sign in with Microsoft Entra ID](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-configure),
[manage Microsoft Entra roles](https://learn.microsoft.com/en-us/azure/postgresql/security/security-manage-entra-users)
and
[access management](https://learn.microsoft.com/en-us/azure/postgresql/security/security-access-control).
Concepts are in
[Microsoft Entra authentication](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-concepts).

1. From the private network path, connect as the Microsoft Entra administrator.
   Use an access token as the password. It worked if the session opens. Do not
   use the administrator for regular database work.
2. Create the database with `CREATE DATABASE`. It worked if the database appears
   in the server's database list.
3. [Connected to the `postgres` database](https://learn.microsoft.com/en-us/azure/postgresql/security/security-connect-with-managed-identity), run
   `select * from pgaadauth_create_principal('<group name>', false, false);`.
   It worked if the result says the role was created.
4. Run `REVOKE ALL ON DATABASE <database> FROM PUBLIC;`. Then, connected to the
   new database, run `REVOKE CREATE ON SCHEMA public FROM PUBLIC;`.
5. Grant the role `CONNECT` and only the privileges it needs.
6. Test with a group member. The member signs in with the exact,
   case-sensitive group name as the user name and their own access token as the
   password. It worked if the member connects to this database and is refused by
   another consumer's database.

## Requirements and traceability

PG-REQ-001 to PG-REQ-006 are design requirements, not an approved baseline.
"Input" marks a value the adopting organisation supplies. GR means a repository
guardrail, ADR an architecture decision record, and HA high availability.

| Source ID | Source | Verification |
| --- | --- | --- |
| PG-SRC-001 | Design assumption: a shared managed PostgreSQL platform for several workload teams. | No approval record, business case, estate or funding. These are adopter inputs. |
| PG-SRC-002 | [Azure Database for PostgreSQL overview](https://learn.microsoft.com/en-us/azure/postgresql/overview). | Used for the managed service and the zone-redundant HA restriction. Other behaviour is cited where used. No source check is recorded. |
| PG-SRC-003 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository files. |
| PG-SRC-004 | [Reference architecture template](../../../template/reference-architecture-template.md), [data patterns](../../patterns/data/README.md), [ADR catalogue](../../standards/decisions/README.md). | Repository files. |

| ID | Requirement and source | Target or acceptance criterion | Design, decision and pattern | Validation and owner |
| --- | --- | --- | --- | --- |
| PG-REQ-001 | Offer a managed PostgreSQL service interface (PG-SRC-001/002). | Each consumer's version, extensions and drivers pass a test before onboarding. Input: supported catalogue. | PG-DEC-001, [pattern](../../patterns/data/private-postgresql-flexible-server.md). | Not run. Owners: platform and consumer. |
| PG-REQ-002 | Bound connectivity, access and data protection (PG-SRC-003). | Public and unapproved paths fail. Unencrypted and unauthorised connections fail. Input: approved client networks and roles. | PG-DEC-002, GR-001/002, [ADR-0003](../../standards/decisions/0003-private-entra-only-postgresql-baseline.md). | Not run. Owners: security and network. |
| PG-REQ-003 | Define availability and recovery by consumer need (PG-SRC-001/004). | A restore and a failover meet the targets. Input: availability target, RPO, RTO, retention, regional recovery need. | PG-DEC-003, [restore runbook](../../runbooks/postgresql.md). | Not run. Owners: service and data owners. |
| PG-REQ-004 | Plan performance, capacity and cost attribution (PG-SRC-003/004). | Load test passes at expected peak. Required tags present. Cost reconciles to an owner. Input: load profile, limits, budget, allocation method. | PG-DEC-004, GR-003, tenancy decision. | Not run. Owners: platform and finance. |
| PG-REQ-005 | Define operations and consumer lifecycle (PG-SRC-001/004). | Each lifecycle activity has a procedure and an owner. Input: support hours, response times, escalation. | PG-DEC-005, operating model. | Not run. Owners: operations. |
| PG-REQ-006 | Trace implementation and controls before promotion (PG-SRC-003/004). | Each applicable guardrail has recorded coverage or a recorded gap. Input: approver and exception record. | PG-DEC-005, [coverage register](../../standards/all-resources/coverage.yaml). | Engineering and security. |

PG-SRC, PG-REQ, PG-DEC, PG-RISK and PG-OPEN identifiers are held in this
document. The [PostgreSQL resource standard](../../standards/postgresql.yaml)
records the separate PG-STD requirements. The [11 December Australia East run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md)
verified the private endpoint connection, public access setting, TLS drift and
configured retention. It used a server without HA. The [12 December diagnostics run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md)
applied a diagnostic setting but observed no database log row. Client DNS,
database login, audit delivery, failover and restore still need evidence.

## Diagrams

### Context and logical view

Guidance, not deployed. Version 0.2, 2026-12-08.
[Editable Mermaid source](../../diagrams/postgresql-platform-context.mmd).
TLS means Transport Layer Security.

```mermaid
flowchart LR
  consumers["External: workload applications"]
  operators["External: platform operators"]

  subgraph platform["PostgreSQL platform responsibility"]
    server["In code: flexible server, public access off"]
  end

  subgraph shared["Shared services (external)"]
    entra["External: Microsoft Entra ID"]
    network["External: network and private DNS"]
    monitor["External: monitoring and incident response"]
    arm["External: Azure management plane"]
  end

  consumers -->|"PostgreSQL over TLS, private path"| server
  consumers -->|"request token"| entra
  consumers -->|"resolve name"| network
  operators -->|"change configuration"| arm
  arm -->|"manage"| server
  operators -->|"administer database over private path"| server
  server -->|"logs and metrics, when configured"| monitor
```

Text description: applications get a Microsoft Entra token, resolve the server
name privately and connect over TLS. Operators change Azure configuration
through the management plane and administer the database over the private
path. These are separate trust boundaries. Server logs, and export to a
workspace, need `diagnostic_settings`. Azure collects platform metrics and the
activity log
[without a diagnostic setting](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings).

### Deployment view

Guidance, not deployed. Version 0.2, 2026-12-08.
[Source](../../diagrams/postgresql-platform-deployment.mmd). Region,
subscription and network placement are adopter inputs. This view shows the module default,
`ZoneRedundant`. The module also accepts `SameZone` or `null` for a server without a standby.

```mermaid
flowchart LR
  pipeline["External: deployment identity and pipeline"]
  state["External: protected Terraform state"]

  subgraph region["One Azure region (adopter input)"]
    subgraph vnet["Existing virtual network (external)"]
      pe["In code: private endpoint in an existing subnet"]
    end
    primary["In code: primary server"]
    standby["In code, default: zone-redundant standby"]
    backup["In code: automated backups"]
  end

  dns["External: private DNS zone"]

  pipeline -->|"read and write"| state
  pipeline -->|"deploy"| primary
  pe -->|"Private Link"| primary
  pe -->|"DNS zone group"| dns
  primary -->|"synchronous replication"| standby
  primary -->|"back up"| backup
```

Text description: one Terraform root deploys one server, its private endpoint
and DNS zone group. The server is a platform service and is not inside the
subnet. The subnet, DNS zone, zone links, state backend and pipeline are
external.

## Variants and key decisions

All decisions are local recommendations that the adopting organisation accepts
or changes. They are not Microsoft requirements. The
[PostgreSQL standard](../../standards/postgresql.md) is this repository's
must-meet list.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| PG-DEC-001 | PG-REQ-001 | Flexible server as the managed service. Self-managed PostgreSQL has a different operating boundary. Confirm engine, extension and vendor compatibility. | Recommended. Platform architect. |
| PG-DEC-002 | PG-REQ-002 | Private endpoint, public access off, Microsoft Entra authentication only, TLS required. Adds DNS and network dependencies. Does not replace authorisation. | Recommended in [ADR-0003](../../standards/decisions/0003-private-entra-only-postgresql-baseline.md). Security and network. |
| PG-DEC-003 | PG-REQ-003 | Zone-redundant HA by default. Test restore separately. HA does not recover from logical corruption and adds cost. Decide geo-redundant backup and key mode before creation (see below). | HA recommended in ADR-0003. Service and data protection owners. |
| PG-DEC-004 | PG-REQ-004 | Choose size and storage after version, region and load testing. | Recommended. Platform and finance. |
| PG-DEC-005 | PG-REQ-005/006 | Send server and audit logs to an approved destination on every server (PG-STD-006). For production, set a CanNotDelete lock (PG-STD-007) and a custom maintenance window. Set a storage alert and decide on autogrow. The module leaves all of these off or unset, and creates no alerts. | Logs and lock required by the standard. Others recommended. Engineering, operations and security. |
| PG-DEC-006 | PG-REQ-001-004 | Compare a single server with distributed complexity and cost before considering elastic clusters. | Recommended. Platform architect. |

**Geo-redundant backup.** With the default, off, the server can never use it.
Microsoft's
[service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/postgresql)
recommends configuring it. Turn it on if consumers need recovery from a region
failure. Leaving it off is a deviation from that guide, so record the reason.
The trade-off of turning it on:

- more backup storage cost
- data is copied to the paired region, so check data residency
- it works only in Azure paired regions
- you cannot restore the copy to a chosen point in time, and up to one hour of
  data can be lost
  ([backup and restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)).

This design has no tested regional recovery.

**Encryption key mode.** Keep service-managed keys unless a documented need,
such as compliance, calls for customer-managed keys. This module cannot build a
server with customer-managed keys.

### Alternatives and variants

| Variant | IDs | Fit and impact |
| --- | --- | --- |
| Shared or separate consumer resources | PG-REQ-001/002/004 | See the tenancy decision. |
| Same-zone or no high availability | PG-REQ-003, PG-DEC-003 | Selectable in the module. For production, record an exception with risk owner, reason and review date. |
| Public network access | PG-REQ-002, PG-DEC-002 | Not offered by the module. Needs a separate design and a GR-001 exception. |
| Virtual network integration | PG-REQ-002 | Microsoft describes [Private Link](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link) as a recommended alternative to it. Not built here. |
| Burstable compute, including for non-production | PG-REQ-004 | The module rejects it. No non-production variant exists. |
| Self-managed PostgreSQL | PG-REQ-001, PG-DEC-001 | Outside this platform. Separate operating and security design. |
| Elastic clusters | PG-REQ-001-004, PG-DEC-006 | **Assessment only.** No design or code. See below. |

## Platform design

### Built baseline

This is what the
[module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md)
defines. The test record covers one deployment in Australia East. It does not establish the availability of this design in other regions.

| Area | Baseline | Can the operator change it? |
| --- | --- | --- |
| Network | Public access off, no firewall rules, one private endpoint with a DNS zone group. The endpoint carries the server tags | No |
| Identity | Microsoft Entra authentication only, with one required administrator. No password or secret fallback | Administrator only |
| TLS | `require_secure_transport` on. Minimum version defaults to TLS 1.2 | `ssl_min_protocol_version`: TLS 1.2 or 1.3 |
| Version | PostgreSQL 15 or later | Yes, within that range |
| Compute | General Purpose or Memory Optimized | Size is a required input |
| Storage | Required input. Autogrow (`storage_autogrow_enabled`) off by default. A full server [becomes read-only](https://learn.microsoft.com/en-us/azure/postgresql/compute-storage/concepts-storage). After growth, raise `storage_mb` to match, or the next apply can replace the server, which deletes the data | Yes |
| High availability | Zone redundant | `SameZone` or none |
| Backup | 7 days retention. Geo-redundant backup off | 7 to 35 days. Geo-redundant backup only at creation |
| Encryption keys | Service-managed | No input for customer-managed keys |
| Maintenance, diagnostics, delete lock | Not set | Yes. See PG-DEC-005 |

The module creates no databases, database roles, alerts, replicas, long-term
backup or policy assignment. It does not turn on Microsoft Defender for
open-source relational databases, which the standard requires (PG-STD-011). A
non-production environment can differ if the security owner accepts the risk. The
module cannot restore a server. See the
[restore runbook](../../runbooks/postgresql.md).

### Building blocks and interfaces

| Building block | Role and requirements | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Flexible server | Database service. PG-REQ-001/003/004 | PostgreSQL clients, versions, extensions, capacity | Platform |
| Identity and access | Administrative and consumer access. PG-REQ-002 | Microsoft Entra ID and database roles | Identity, security, platform |
| Network and DNS | Private path. PG-REQ-002 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md). Subnet, DNS zone and links. The recommended zone name is `privatelink.postgres.database.azure.com`. The module accepts any private DNS zone ID, so check it | Network |
| Protection and telemetry | PG-REQ-003/005 | Backup settings, workspace, alert routing | Platform, data protection, monitoring |

### Versions

Microsoft's
[version policy](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-version-policy)
sets the end of standard support for each major version. The standard requires a
version still inside standard support (PG-STD-009). The module accepts 15 or
later. Check the policy before you choose a version.

**Cost warning:** servers on unsupported versions are enrolled automatically in
paid
[extended support](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/extended-support).
Charges apply after any applicable grace period unless the server is upgraded.

Inventory your servers and act:

| Version | Position | Action |
| --- | --- | --- |
| 11, 12, 13 | Standard support ended on 31 July 2026. Extended support billing started on 1 September 2026 | Upgrade now. Extended support for version 11 ends on 31 March 2027 |
| 14 | Standard support ends on 31 January 2027 | Upgrade before then |
| 15 | Standard support ends on 11 November 2027, less than a year away | Prefer a later version for new servers, and plan the upgrade of existing ones |

The preference for a later version is our recommendation. Test it for
compatibility.

### Availability and recovery

- A major in-place version upgrade or conversion of a primary server into a
  read replica disables HA. Re-enable and verify HA after the operation before
  declaring the change complete. Azure CLI 2.87.0 and later use
  `--zonal-resiliency`. Same-zone fallback requires a separate choice. Do not assume that the Terraform provider exposes the
  same interface ([configure HA](https://learn.microsoft.com/en-us/azure/postgresql/high-availability/how-to-configure-high-availability)).
- The HA standby does not serve client traffic and is not a backup. Use
  point-in-time restore for user errors
  ([reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql)).
- Point-in-time restore creates a **new server without HA**. Allow for
  re-establishing HA, access and client connections in your RTO
  ([backup and restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)).
- Deleting a server deletes its backups. See
  [data loss and irreversible choices](#data-loss-and-irreversible-choices).
- New zone-redundant HA, the module default, is temporarily blocked in Brazil
  South, Central India, East Asia, East US, East US 2, Germany West Central,
  Mexico Central, North Europe, Qatar Central, South Central US, Southeast
  Asia, West Europe and West US 2
  ([overview](https://learn.microsoft.com/en-us/azure/postgresql/overview), list
  read 2026-12-08).
- The overview page contradicts itself about those regions. One footnote says
  only new zone-redundant HA is blocked. Another, with the same symbol, says all
  new server deployments are blocked. Assume the stricter reading until
  confirmed.
- To confirm a region, raise an Azure support request. Ask whether it accepts
  both a new server and zone-redundant HA for your subscription. A
  [capabilities command](https://learn.microsoft.com/en-us/powershell/module/az.postgresqlflexibleserver/get-azpostgresqlflexibleservercapabilitiesbylocation)
  lists zone-redundant HA support. Whether it shows temporary blocks is
  unverified.
- Read replicas are asynchronous and backups are not taken from them
  ([read replicas](https://learn.microsoft.com/en-us/azure/postgresql/read-replica/concepts-read-replicas)).
- The Burstable tier supports neither HA nor read replicas
  ([reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql),
  [read replicas](https://learn.microsoft.com/en-us/azure/postgresql/read-replica/concepts-read-replicas)).
- Choose a backup method that matches the retention period and the recovery
  unit. Use the following checks before selecting storage.

#### Choose the recovery path

| Recovery need | Design choice | Constraint that changes the decision |
| --- | --- | --- |
| Undo a bad write within the automated backup window | Restore to a new server at a point in time. Automated backups support up to 35 days. | All databases share the restore point. To recover one tenant, copy and reconcile its data separately. |
| Keep long-term copies using generally available vaulted backup | Protect the primary server. Schedule weekly logical backups for up to ten years. Restore to files and import with database tools. | At most **1 TB of user data**, regardless of provisioned disk size. Above that, backup fails. No Premium SSD v2, replica backup or individual database restore. |
| Evaluate daily vaulted backup or direct server restore | Assess the v2 preview separately. It uses physical snapshots and supports Premium SSD v2. | Preview limits and eligibility differ. Require a successful restore rehearsal before relying on this option. |

The generally available service excludes databases owned by `azuresu` or
`azure_pg_admin`, including the default `postgres` database. Keep consumer
data out of them. Compare [long-term backup options](https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-overview)
with the
[support matrix](https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-support-matrix).

#### Return clients to service

Budget recovery time through to the first successful application transaction.
The [restored server](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)
has a new address. Point-in-time restore keeps the source networking mode.
The module uses Private Link on a server with public network access disabled.
A restore cannot switch that server to delegated-subnet integration. Keep
public access disabled, recreate the private endpoint and check name resolution
and a TLS connection from an authorised client. A delegated-subnet source can
restore into the same or another virtual network. In either case, check
identity, permissions, server parameters, monitoring and high availability. Stop conflicting writes, reconcile the recovery point
and redirect clients only after the application tests pass. The
[restore runbook](../../runbooks/postgresql.md) covers cutover and rollback.

### Assessment only: elastic clusters

Elastic clusters spread data across several nodes. No design, pattern or code
exists here. Do not offer elastic clusters as a platform variant.

Before any exception, assess:

- distribution keys, cross-shard queries and transactions
- extensions and endpoints
- node capacity, skew and rebalancing
- HA, backup and restore
- network access, region and release status.

Do not assume flexible server features transfer unchanged
([elastic clusters](https://learn.microsoft.com/en-us/azure/postgresql/elastic-clusters/concepts-elastic-clusters)).
All nodes must use the same compute and storage tier
([elastic clusters](https://learn.microsoft.com/en-us/azure/postgresql/elastic-clusters/concepts-elastic-clusters)).
Elastic clusters are not supported on Cobalt 200, Microsoft's Arm64 processor
([overview](https://learn.microsoft.com/en-us/azure/postgresql/overview)).

### Enterprise integration

| Area | Dependency and responsibilities | Gap or input |
| --- | --- | --- |
| Landing zone | Enterprise supplies placement and policy scope. Platform defines server boundaries. | Placement and region: inputs. |
| Identity | Identity team supplies identities. Platform manages privileged access. Consumer manages application identities and grants. | Emergency access: input. |
| Networking | Network team supplies connectivity and DNS. Consumer tests its client. | Operator access path: input. |
| Governance | Governance owns policy scopes and exceptions. Platform maintains tags. | Tag values and exception record: inputs. |
| Monitoring | Monitoring team supplies collection and routing. Platform responds to service incidents. | Workspace, retention, escalation: inputs. |

## Security and threat model

Assets: database contents, administrative identities, Azure control of the
server, backups, keys and logs. Trust crossings: client to service, operator to
management plane and database, platform to shared services. No formal threat
model or risk acceptance exists. The security owner leads one.

| Risk | Requirements and controls | Mitigation and owner | Tests and residual risk |
| --- | --- | --- | --- |
| PG-RISK-001: unauthorised or cross-consumer access | PG-REQ-002, GR-001/002 | Least privilege and the tenancy decision. Platform and security. | Allowed and denied tests not run. Compromised identities and drift remain. |
| PG-RISK-002: interception or token theft | PG-REQ-002, GR-002 | TLS required, certificate and host name verification, short-lived Microsoft Entra tokens. Identity and security. | Client tests not run. Unsupported clients and stolen tokens remain. |
| PG-RISK-003: deletion, corruption or key loss. Deleting the server deletes its backups | PG-REQ-003, GR-002 | Delete lock, retention, independent copy, tested restore. Platform and data owner. | Restore not run. Data loss remains. |
| PG-RISK-004: shared capacity exhaustion, or full storage that makes the server read-only | PG-REQ-004/005 | Capacity and storage alerts, autogrow decision, budgets. Platform and finance. | Load tests not run. Contention remains. |
| PG-RISK-005: misuse of Azure control-plane rights (replace the administrator, enable public access, add firewall rules, remove the lock, delete the server, restore a copy) | PG-REQ-002/006, GR-001/002 | Least-privilege and time-bounded Azure roles, separate from database administration. Policy. Alerts on activity log changes. Security and platform. | Not designed or tested. Privileged insiders remain. |
| PG-RISK-006: audit evasion (diagnostics not set or removed, logging turned down, no database audit) | PG-REQ-002/005 | Send logs to a workspace that server operators cannot change. Alert on diagnostic and parameter changes. Decide how to meet database audit logging (PG-STD-006). Security and monitoring. | Database audit logging is not configured by the module and its setup is **unverified** here. |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Gap and owner |
| --- | --- | --- | --- |
| [Private PostgreSQL flexible server](../../patterns/data/private-postgresql-flexible-server.md), buildable | Built baseline, availability and recovery | PG-REQ-001-006 | Australia East test kit only. Restore and failover still need a rehearsal. |

## Well-Architected Framework and evidence

A platform lens, not certification. See the
[pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars),
Microsoft's
[PostgreSQL service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/postgresql)
and the [Microsoft advice](../../standards/postgresql.md#also-advised-by-microsoft), which
records what is not covered.

| Pillar | Requirements and decisions | Trade-off or gap |
| --- | --- | --- |
| Reliability | PG-REQ-003, PG-DEC-003 | Targets are inputs. Restore and failover untested. Geo-redundant backup off by default, against the service guide. |
| Security | PG-REQ-002, PG-DEC-002 | Threat review and tests absent. |
| Cost Optimization | PG-REQ-004, PG-DEC-004 | Drivers: compute, HA standby, storage, backup beyond the included amount, replicas, long-term backup, private endpoint and log ingestion. No estimate. |
| Operational Excellence | PG-REQ-005/006, PG-DEC-005 | Only a restore runbook exists. Microsoft says to use a [custom maintenance schedule](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-maintenance) for production. |
| Performance Efficiency | PG-REQ-004, PG-DEC-004 | Load profile, connection pooling and test method missing. |

## Operating model and consumer lifecycle

Responsibilities are recommended. Thresholds, times and contacts are inputs.

| Activity | Platform responsibility | Consumer or dependency responsibility | Procedure or open item |
| --- | --- | --- | --- |
| Onboarding | Check version, extensions, tenancy, network, access and protection. | Supply compatibility, usage, classification, region, identity and recovery needs. Test the client. | [Onboarding steps](#required-decision-tenancy). Intake format: PG-OPEN-001. |
| Monitoring and escalation | Watch HA health, storage used, compute, connections, failed sign-ins, maintenance and backup state, and control-plane changes. Triage and escalate. | Own application alerts. | Signal names, thresholds and routes: PG-OPEN-006. |
| Recovery | Follow the [restore runbook](../../runbooks/postgresql.md). | Validate data and application. Approve cutover. | Untested: PG-OPEN-003. |
| Upgrade and change | Track version end of support and upgrade before paid extended support starts. Test the upgrade outside production. Check the Terraform plan does not replace the server. | Test compatibility. | Major upgrade and rollback procedure: PG-OPEN-007. An in-place downgrade is assumed unavailable (unverified). |
| Exceptions and deprecation | Record scope, risk, controls, approver and expiry. Give notice before retiring a version or variant. | Risk owner accepts. Consumer migrates. | Notice period and record: PG-OPEN-007. |
| Migration and export | Provide a private path and Microsoft Entra access for migration tools. | Choose and test the transfer method. Confirm the export is usable. | Method, tool authentication and cutover: PG-OPEN-008. |
| Offboarding | Revoke access. Retire after retention, export and disposal review. **Deleting the server deletes its backups**, so confirm a readable independent copy first. | Data owner confirms export, retention and deletion. | PG-OPEN-008. |

## Deployment and guardrails

| Requirements | Component and root | Inputs and dependencies | Status and owner |
| --- | --- | --- | --- |
| PG-REQ-001-006 | [Module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md) and [single-service root](../../../infra/terraform/examples/postgresql-flexible-server/README.md), which exposes the module's production inputs | Resource group, subnet, DNS zone, Entra administrator, version, size, storage and tags. State backend and deployer permissions: inputs. The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) runs its documented networking subset. It does not compose PostgreSQL. | Test kit run recorded for Australia East. Validate the target configuration separately. |

Work in this order. The suppliers are recommended roles.

1. Platform and consumer: record the tenancy option, and the creation-time
   choices in PG-DEC-003. Done when each has an approver.
2. Platform: confirm the region accepts the server and the HA mode (see
   [availability and recovery](#availability-and-recovery)).
3. Get the prerequisites. Done when you hold every value:
   - network team: private endpoint subnet and private DNS zone, linked to each
     client network
   - identity team: Microsoft Entra administrator, preferably a group
   - governance: values for the `cost_centre`, `owner`, `environment` and
     `data_classification` tags
   - platform: resource group, region, version, size and storage.
4. Engineering: run `terraform init -backend=false`, `terraform validate` and
   `terraform test` in the single-service root. Done when all pass. These do not
   contact Azure.
5. Engineering: configure an approved remote state backend. Plan, review and
   apply steps for Azure are **not written or tested** (PG-OPEN-004). Do not
   apply a plan that replaces a server.
6. Platform: set what the module leaves out (PG-DEC-005 and Defender), create
   [consumer access](#required-decision-tenancy), then run the
   [checks after deployment](#validation-checklist).

Automated control coverage for GR-001, GR-002 and GR-003 is recorded in the
[guardrail coverage register](../../standards/all-resources/coverage.yaml). Read
it rather than assuming coverage from this document. No live Azure Policy
assignment or enforcement is evidenced.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| PG-REQ-002, PG-RISK-001/005 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) and [GR-005](../../standards/all-resources/GR-005-least-privilege.md), PG-STD-004 | Module requests Entra-only access. Verify actual database grants, denied callers and privileged management rights. |
| PG-REQ-003, PG-RISK-003 | [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) and [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), PG-STD-007/010 | Verify lock, key dependencies, independent recovery copy and timed restore. Historical test used no lock or HA. |
| PG-REQ-002/005, PG-RISK-006 | [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), PG-STD-006 | Diagnostic configuration was attempted, but no row arrived. Establish audit emission, protected destination and alerts. |
| PG-REQ-002/005/006 | [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Check supported version, approved data/backup locations, reviewed changes and drift. Existing GR-001–003 checks remain partial configuration evidence. |

## Promotion gates and acceptance

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements with targets, tenancy, contract and gaps. | Architect and service owner. Outstanding. |
| Architecture approval | Threat model, trade-offs, ADR-0003, exceptions and responsibilities accepted. | Architecture, security, engineering, operations. Outstanding. |
| Deployable | Version compatibility, control tests, state, permissions and runbooks verified. | Engineering, security, operations. Outstanding. |
| Environment verification | Configuration, assignments, client paths and recovery verified. | Environment owner. Separate authorisation. |

## Validation checklist

- [ ] Supply targets, owners, tenancy and contract inputs.
- [ ] Review boundaries, threat model, controls and residual risks.
- [ ] Verify versions, extensions, region, identity, networking, HA and recovery.
- [ ] Review coverage register entries and test results.
- [ ] Exercise onboarding, operations, upgrade, restore and offboarding.
- [ ] Record gate acceptances and environment evidence.

After deployment, check each result in the target environment.
The [11 December run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md) checked selected server settings, drift and teardown in Australia East.
It proved no client DNS, login, TLS rejection, database grants, HA, lock or recovery outcome.
The [12 December diagnostics attempt](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md) applied a setting but found no log row.
Successful log delivery remains unproved.

- [ ] From each client network, the server name resolves to the private
      endpoint's private address.
- [ ] An approved identity signs in with a Microsoft Entra token.
- [ ] Public, unapproved, unencrypted and unauthorised connections fail.
- [ ] Public network access shows disabled, with no firewall rules.
- [ ] HA reports healthy in the agreed mode.
- [ ] Logs arrive in the workspace. Microsoft says data
      [should start within 90 minutes](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings).
- [ ] The delete lock, backup retention and geo-redundant backup match your
      decisions.

## Open items

| ID | Related IDs | Gap or action | Owner | Status |
| --- | --- | --- | --- | --- |
| PG-OPEN-001 | PG-REQ-001-006 | Supply targets, owners, tenancy, intake format and support hours. | Service owner | Open |
| PG-OPEN-002 | PG-DEC-001-004, PG-DEC-006 | Verify extensions, regions, limits, elastic cluster claims and tool authentication against Microsoft Learn. | Evidence verifier and platform | Open |
| PG-OPEN-003 | PG-RISK-001-006 | Complete threat model, isolation, restore and failover tests, and risk acceptance. | Security and data owners | Open |
| PG-OPEN-004 | PG-REQ-006 | Plan against Azure, define state and deployer permissions, review control coverage. | Engineering and policy | Open |
| PG-OPEN-005 | PG-REQ-005 | Render and review the diagrams. Agree promotion gates. | Platform architect | Open |
| PG-OPEN-006 | PG-REQ-005 | Define signals, thresholds, alert routes and escalation. | Operations | Open |
| PG-OPEN-007 | PG-REQ-005 | Write upgrade, rollback, exception and deprecation procedures. | Operations | Open |
| PG-OPEN-008 | PG-REQ-005 | Write migration, export and offboarding procedures. | Operations and data owner | Open |

## Related artefacts and sources

- [Database selection guide](../../tech-select-guide/technology-selection-guide-databases.md).
- [Private PostgreSQL pattern](../../patterns/data/private-postgresql-flexible-server.md),
  [restore runbook](../../runbooks/postgresql.md),
  [PostgreSQL standard](../../standards/postgresql.md) and its
  [Microsoft advice](../../standards/postgresql.md#also-advised-by-microsoft).
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and
  [ADR-0003](../../standards/decisions/0003-private-entra-only-postgresql-baseline.md), both
  Recommended. [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md),
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- The Azure test record covers the kit configuration only. It does not establish workload compatibility or recovery time.
- The recovery choices above link to the Microsoft Learn backup and restore guidance.
