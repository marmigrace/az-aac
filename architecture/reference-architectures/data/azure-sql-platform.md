---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure SQL platform reference architecture

This is a design for a shared, managed SQL database service on Azure. It covers
Azure SQL Database, including the Hyperscale service tier, and Azure SQL Managed
Instance. A service tier is the level of the product that sets its performance,
size and price.

It is for platform architects, engineers and operators who offer that service to
workload teams. It does not design a workload schema or an application.
The [SQL Database pattern](../../patterns/data/azuresql-standard.md) covers one General Purpose database on a private logical server.
Approval and Azure testing remain open.

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.1 |
| Domain | Data, with networking, security, management and governance dependencies |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08. |

## Start here

Do these in order:

1. [Choose the variant](#choose-the-variant).
2. Read the [choices you cannot easily undo](#choices-you-cannot-easily-undo)
   and the [data-loss warnings](#data-loss-warnings).
3. If you already run Hyperscale, check the
   [Azure Hybrid Benefit end date](#act-now-azure-hybrid-benefit).
4. Follow the [build steps](#build-steps) in a non-production environment.

### Choose the variant

A logical server is the Azure resource that groups SQL Database databases and
holds their server-level settings. A managed instance is a SQL Server style
instance that Microsoft operates inside your virtual network (VNet).

| What the workload needs | Azure SQL Database | Azure SQL Managed Instance |
| --- | --- | --- |
| SQL Server Agent | No. Elastic jobs are the alternative. | Yes |
| Native three-part queries or transactions across databases | Assess elastic queries and transaction support separately | Yes, within the instance |
| CLR (.NET code in the database), Database Mail, Service Broker | No | Yes |
| Linked servers | No | Yes, with limits |
| Distributed transactions (MS DTC) | No | Yes |
| Native backup restored to SQL Server | No | Only SQL Server 2022 or 2025, with [conditions](#leaving-managed-instance) |
| Network model | Public endpoint or private endpoint | Deployed into your subnet |
| Maximum compute and storage | 192 vCores, 1 GB to 128 TB (largest sizes need Hyperscale) | 128 vCores, 32 GB to 16 TB (32 TB on Next-gen General Purpose) |

A vCore is a virtual processor core. The table comes from the Microsoft
[features comparison](https://learn.microsoft.com/en-us/azure/azure-sql/database/features-comparison).

- Choose SQL Database for an application that needs none of the instance
  features above.
- Choose Managed Instance when the application needs one or more of them.
- Choose SQL Server on Azure Virtual Machines when neither fits or the vendor
  does not support them. This design does not cover it.
- If you are unsure, list every feature and job step the application uses and
  test them on Managed Instance. The
  [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
  covers vendor and existing applications. It does not assess SQL Database
  single databases or elastic pools.

### Choices you cannot easily undo

| Choice | Why it is hard to undo |
| --- | --- |
| Moving a database to Hyperscale | Only a database previously migrated to Hyperscale can reverse migrate (move back). It can go only to General Purpose, within 45 days of the original migration. |
| Hyperscale zone redundancy and backup storage redundancy | Choose them when creating the Hyperscale database. To add zones to an existing single database, plan a copy and cutover. See [zone redundancy](https://learn.microsoft.com/en-us/azure/azure-sql/database/enable-zone-redundancy). |
| Managed Instance update policy | The update policy sets which SQL Server engine version the instance follows. Every upward change is permanent. |
| Managed Instance subnet range | The address range cannot be changed while resources exist in the subnet. |
| Failover group DNS zone for Managed Instance | The secondary instance must share the primary's DNS zone. You set it when you create the secondary. |

### Data-loss warnings

**Warning:** deleting a logical server or a managed instance deletes all its
databases. A deleted managed instance cannot be restored. A deleted logical
server cannot be restored unless soft delete retention (preview) applies. See
[what survives deletion](#delete-protection).

**Warning:** if you use your own encryption key and lose it, or lose an old
version of it, databases and backups can become unreadable. See
[customer-managed keys](#customer-managed-keys).

### Act now: Azure Hybrid Benefit

Azure Hybrid Benefit lets you use SQL Server licences you already own to lower
the Azure price. For existing Hyperscale single databases with provisioned
compute, it applies to compute only until **December 2026**. That is this month.
The source gives no day. New Hyperscale databases cannot use it.

1. The cost owner (your organisation names this person) lists Hyperscale single
   databases that use the benefit.
2. The cost owner checks their current billing now and budgets for the change.

The price after the end date and the exact day are **unverified**. The cost
owner confirms both
([Hyperscale overview](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale)).

## Business need and platform outcome

This design assumes that several workload teams need a shared, managed database
platform (SQL-SRC-001). The recommended outcome is a reusable service boundary
for provisioning, access, protection and operation. It is not a workload schema
or application design. Your organisation supplies the programme, approval
record, business case, baseline, target estate, funding, requirements and
service acceptance. None is supplied here.

## Applicability and boundaries

Consider Azure SQL Database or Azure SQL Managed Instance when the managed
service fits the consumer's compatibility, vendor support and operational
needs. A consumer is a workload team that uses the platform.

SQL Server on Azure VMs is a separate infrastructure (IaaS) alternative. It is
not a managed database variant in this platform. Use the
[database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
and verify its product-specific claims.

- Consumers own schemas, queries, application authorisation and workload
  recovery validation.
- The platform team is recommended to own resource provisioning and service
  operations.
- Enterprise teams provide the landing zone (the prepared Azure environment),
  identity, network, DNS and monitoring. Their readiness, placement and owners
  are unverified.

Shared resources do not automatically provide tenant isolation. No current or
target deployment is evidenced.

Out of scope: SQL Database elastic pools, the serverless compute option and the
older DTU purchasing model (including Basic, Standard and Premium tiers). This
design does not cover them.

### Platform service contract

| Element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request database capacity and access. Database client and Azure management interfaces, versions and eligibility remain to be agreed. | Platform and consumer roles recommended. SQL-SRC-001/002. |
| Variants and prerequisites | Database and Managed Instance are candidates, not an approved catalogue. Consumers supply compatibility, isolation, region, performance, classification, recovery and network needs. Validate feature and version combinations. | Platform, consumer, network and security. Agreement unverified. |
| Service expectations | Availability, support hours, capacity, recovery point and time objectives (RPO/RTO), retention, costs and onboarding lead time are unverified. | Service and business owners to agree. No service level objective (SLO) evidence. |
| Ownership and boundaries | Platform manages agreed service configuration and incidents. Consumer owns data and application tests. Enterprise teams operate shared dependencies. Microsoft provides the selected Azure service. Exact support and escalation boundaries need agreement. | Roles and provider responsibilities unverified for the chosen variant. |

## Requirements and traceability

SQL-REQ-001–006 are design requirements derived from the assumed need and
repository guidance. They are not an approved requirements baseline. Acceptance
criteria and actual consumer needs are missing.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| SQL-SRC-001 | Request used to draft this design, 2026-12-08. | Not an approval. No programme approval evidence supplied. |
| SQL-SRC-002 | [Microsoft Learn: Azure SQL overview](https://learn.microsoft.com/en-us/azure/azure-sql/azure-sql-iaas-vs-paas-what-is-overview?view=azuresql). | Checked during authoring 2026-12-08: Azure SQL includes Database, Managed Instance and SQL Server on VM. No independent verification for this design. Does not verify configuration, tiers or recovery. |
| SQL-SRC-003 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository files inspected, revision unrecorded. GR-001 applies to connecting networks. |
| SQL-SRC-004 | [Template](../../../template/reference-architecture-template.md), [data patterns](../../patterns/data/README.md) and [ADR catalogue](../../standards/decisions/README.md). | Repository files inspected, revision unrecorded. |

A guardrail (GR) is a repository rule for all resources. An ADR is an
architecture decision record.

| ID | Requirement and source | Design, decision, pattern and guardrail trace | Acceptance and validation |
| --- | --- | --- | --- |
| SQL-REQ-001 | Offer a managed SQL service interface (SQL-SRC-001/002). | SQL-DEC-001, SQL-DEC-006. Managed service block. See [pattern selection](#pattern-selection) for the General Purpose variant. | Variant, interface versions and compatibility tests unverified. Platform and consumer. |
| SQL-REQ-002 | Bound connectivity, access and data protection (SQL-SRC-003). | SQL-DEC-002. GR-001/002. SQL-RISK-001/002. The example uses a private endpoint and Microsoft Entra authentication only. | Positive and negative access, DNS, transport and encryption tests absent. Security and network. |
| SQL-REQ-003 | Define availability and recovery by consumer need (SQL-SRC-001/004). | SQL-DEC-003. Protection block. The example sets short-term retention. GR-002 for encryption. | RPO/RTO, failure scenarios and restore test unverified. Service and data owners. |
| SQL-REQ-004 | Plan performance, capacity and cost attribution (SQL-SRC-003/004). | SQL-DEC-004. GR-003. The example fixes the tier and accepts tags. | Load profile, limits, budgets and effective tags unverified. Platform and finance. |
| SQL-REQ-005 | Define operations and consumer lifecycle (SQL-SRC-001/004). | SQL-DEC-005. Operating model. See the [SQL Database runbook](../../runbooks/azure-sql.md). | Runbooks, support and handover unverified. Operations. |
| SQL-REQ-006 | Trace implementation and controls before promotion (SQL-SRC-003/004). | SQL-DEC-005. Deployment and guardrail tables. Managed Instance remains separate. | Components, tests and enforcement unverified. Engineering and security. |

| Record and stable ID | Version and source of truth | Provenance, downstream links and verification |
| --- | --- | --- |
| SQL-SRC-001–004, SQL-REQ-001–006, SQL-DEC-001–006 | This design, 0.1, pending owner agreement. Repository revision unrecorded. | Local recommendations, not approved requirements or ADRs. Platform architect to review. |
| ADR-0001, GR-001–003 | Linked repository records, revision unrecorded. | ADR-0001 is Recommended. Guardrails state intent, not live enforcement. Security and network to verify applicability. |
| Pattern, deployment, tests and evidence | [SQL Database mock plan tests](../../../infra/terraform/modules/data/azure-sql/tests/baseline.tftest.hcl) check selected settings. | SQL-REQ-001–006. Engineering and policy owners must verify the deployed configuration and enforcement. |

No shared machine-readable traceability model is evidenced. The repository
owner should confirm the canonical model and revisions. Links do not establish
implementation, assignment or approval.

## Platform architecture

### Topology and flows

Recommended variant boundaries, guidance 0.2, updated 13 December 2026. The platform architect owns this view.
[Editable Mermaid source](../../diagrams/azure-sql-platform-logical.mmd) and [standalone SVG](../../diagrams/azure-sql-platform-logical.svg). The view describes the proposed design.
Solid arrows show initiated flows. Dashed arrows show optional recovery or replication paths.

```mermaid
flowchart TB
  accTitle: Azure SQL platform logical variants
  accDescr: Proposed SQL Database and Managed Instance variants. Private endpoints, management and audit flows are separate. Retained backups are distinct from optional like-for-like regional replication targets.
  client["External: authorised clients"]
  identity["External: Entra identity"]
  ops["External: privileged operators"]
  subgraph db["Recommended: SQL Database variant"]
    pe["Private endpoint in client network"]
    sql["SQL Database service outside subnet"]
    pe -->|"Private SQL connection"| sql
  end
  subgraph mi["Recommended: Managed Instance variant"]
    instance["Managed Instance in delegated subnet"]
  end
  logs["External: approved monitoring"]
  backup["Selected: retained backup storage"]
  dbReplica["Optional: SQL Database secondary"]
  miReplica["Optional: Managed Instance failover target"]
  client -->|"Obtain token"| identity
  client -->|"Private SQL path if selected"| pe
  client -->|"VNet-local or approved private endpoint path"| instance
  ops -->|"Authorised management changes"| sql
  ops -->|"Authorised management changes"| instance
  sql -->|"Approved audit signals"| logs
  instance -->|"Approved audit signals"| logs
  sql -->|"Selected backup protection"| backup
  instance -->|"Selected backup protection"| backup
  sql -.->|"Optional active geo-replication or failover group"| dbReplica
  instance -.->|"Optional failover group replication"| miReplica
```

Choose one variant. SQL Database includes Hyperscale where selected. Its private endpoint does not place the database service in the subnet.
Managed Instance needs its own delegated subnet. Client private endpoints do not replace its replication network requirements.
Regional replication, retained backups and independent recovery have different failure boundaries. None is implemented or proved by this figure.

Text view:

1. A consumer sends database requests through an agreed network and identity
   boundary to the selected managed service.
2. Operators make management changes through a separate privileged boundary.
3. Telemetry flows to an external monitoring capability.
4. Protection and recovery depend on selected service options and operating
   procedures.

DNS, connectivity and identity are provided from outside the platform. Regional
placement and cross-region paths are unverified. No component is asserted
deployed.

### Components, standards and interfaces

The [Azure SQL standard](../../standards/azure-sql.md) lists the required
settings. The example tests selected plan values. SQL-specific guardrail coverage remains open.

| Building block | Platform role and requirements | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Azure SQL Database or Managed Instance | Managed database capability. SQL-REQ-001/003/004. | Client protocol and version compatibility, isolation and capacity choices unverified. SQL-SRC-002 establishes the product distinction only. | Platform. Live configuration unverified. |
| Identity and access | Separate administrative and consumer access. SQL-REQ-002. | Microsoft Entra authentication only, under GR-002 least privilege and managed identity preference. | Identity, security and platform. Not tested. |
| Network and DNS | Controlled paths. SQL-REQ-002. | GR-001 and recommended [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md). Verify each variant's networking, DNS and public-access controls independently. | Network. No client path tests. |
| Protection and telemetry | Recovery, auditing and operations. SQL-REQ-003/005. | Backup settings, key ownership, auditing, monitoring and alert routing differ by variant and enterprise services. | Platform, data protection and monitoring. Evidence absent. |

### Enterprise integration

| Area | Interface, dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies placement and policy scope. Platform defines resource boundaries. Consumer specifies isolation and region. | Baseline and placement unverified. |
| Identity | Identity team supplies identities. Platform manages privileged service access. Consumer manages application identities and database grants. | Roles and emergency access unverified. |
| Networking | Network team supplies connectivity and DNS. Platform configures the service boundary. Consumer tests its client. | Variant-specific paths and resolution not tested. |
| Governance | Governance owns policy scopes and exceptions. Platform maintains tags. Consumer supplies classification and allocation inputs. | Assignment, tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team supplies collection and routing. Platform responds to service incidents. Consumer owns application symptoms. | Signals, retention and escalation unverified. |

## Technical design and decisions

All decisions below are local recommendations. They are not accepted ADRs or
Microsoft requirements. Relevant enterprise ADR candidates and decision rights
remain unagreed.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| SQL-DEC-001 | SQL-REQ-001 | Offer Database and Managed Instance as separate candidates, not one interchangeable SQL service. Select on [tested compatibility and operating boundary](#choose-the-variant). The VM alternative adds operating system and database administration. | Recommended. Platform architect, authority unverified. |
| SQL-DEC-002 | SQL-REQ-002 | Apply GR-001/002: private path, public access off, TLS 1.2 or later, Microsoft Entra authentication only, least privilege and documented exceptions. Private paths add DNS and network dependencies. They do not replace authorisation. | Recommended. Security and network. ADR-0001 Recommended. |
| SQL-DEC-003 | SQL-REQ-003 | Select availability and recovery options against agreed failure scenarios, and test restore independently. High availability (HA) does not recover from logical corruption. Greater protection can cost more. | Recommended. Service and data protection owners unverified. |
| SQL-DEC-004 | SQL-REQ-004 | Confirm compute, storage and tier only after compatibility, regional availability and load testing. Performance and cost compete. | Recommended. Platform and finance unverified. |
| SQL-DEC-005 | SQL-REQ-005/006 | Establish support, versioned change and control evidence before promotion. Do not present scaffolding as a deployment. | Recommended. Engineering and operations unverified. |
| SQL-DEC-006 | SQL-REQ-001–004 | Start a new SQL Database on the [Hyperscale tier](#sql-database-hyperscale), as Microsoft recommends. Select only after vendor compatibility, feature inventory, network mode, region, licensing, failover and restore tests. | Recommended. No variant or tier is accepted. Platform architect, authority unverified. |

### Alternatives and variants

| Variant | IDs | Fit, impact and verification |
| --- | --- | --- |
| Azure SQL Database | SQL-REQ-001/003/004. SQL-DEC-001/003/004/006. | Managed database candidate. Validate compatibility, tier, scale, HA and recovery with current primary sources and workload tests. |
| Azure SQL Managed Instance | SQL-REQ-001/003/004. SQL-DEC-001/003/004. | Separate managed instance candidate for instance features. Validate required features, networking, tiers and recovery. Do not assume SQL Database behaviour. |
| SQL Server on Azure VM | SQL-REQ-001. SQL-DEC-001. | IaaS alternative outside this service, for needs that cannot fit a managed option. Infrastructure and database operations differ. |
| Private or controlled public connectivity | SQL-REQ-002. SQL-DEC-002. | A private path is the GR-001 default **where supported**, not a universal topology. Verify each variant. Public access or no private endpoint needs a documented, approved exception and compensating controls. |

## Selected variants: Managed Instance and SQL Database Hyperscale

Managed Instance and SQL Database Hyperscale have deeper coverage here. This
follows the 2026-12-08 request and the
[database selection guide](../../tech-select-guide/technology-selection-guide-databases.md).
Coverage is not approval. Acceptance criteria and workload objectives remain
unverified. SQL-REQ-001–006, the service contract, threats,
guardrail gaps and gates apply to both.

The product statements in this document were checked against the linked
Microsoft pages during authoring on 2026-12-08, unless marked unverified. No
independent reviewer has checked them (SQL-OPEN-002). Nothing was tested in
Azure. Confirm current service and region support before design.

### SQL Database

Choose a tier for each new database:

| Tier | Choose it when | Size and notes |
| --- | --- | --- |
| Hyperscale (start here) | The database is new or being modernised, for online transaction processing (OLTP) or mixed transaction and analytics (HTAP) work. | 2 to 192 vCores, 10 GB to 128 TB. Moving to it is hard to undo. |
| General Purpose | Testing shows a general workload does not need Hyperscale, and you accept 5 to 10 ms storage latency. | 2 to 128 vCores, 1 GB to 4 TB. |
| Business Critical | You need 1 to 2 ms latency, a readable secondary copy or in-memory features. | 2 to 128 vCores, 1 GB to 4 TB. Microsoft puts the cost at about 2.7 times General Purpose. |

Microsoft pages differ on the default. The Hyperscale page calls Hyperscale
"recommended and default" for new OLTP and HTAP work. The
[vCore tiers page](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tiers-sql-database-vcore)
calls General Purpose the default for most general workloads. The repository
selection guide still treats Hyperscale as an exception that needs an owner
rationale. No rationale is recorded, so this design does not apply that
exception.

Configure each logical server like this:

- **Authentication:** set a Microsoft Entra administrator, then turn on
  [Microsoft Entra-only authentication](https://learn.microsoft.com/en-us/azure/azure-sql/database/authentication-azure-ad-only-authentication).
  This turns SQL authentication (database user names and passwords) off. Use SQL
  authentication only as a recorded, approved GR-002 fallback.
- **Check before you turn it on:** it does not support elastic jobs, SQL Data
  Sync or some transactional replication. It also does not support SQL Insights
  (preview) or `EXEC AS` for group members. Change data capture has caveats.
- **Public access:** set public network access to Disabled. Do not create broad
  firewall rules. Set the value explicitly, because Microsoft pages differ on
  the default
  ([connectivity settings](https://learn.microsoft.com/en-us/azure/azure-sql/database/connectivity-settings)).
- **Private endpoint and DNS:** create a
  [private endpoint](https://learn.microsoft.com/en-us/azure/azure-sql/database/private-endpoint-overview)
  (a private network address for the server) and private DNS. A private endpoint
  alone does not block the public route. Clients connect with
  `<server>.database.windows.net`.
- **Connection policy:** set Redirect explicitly, not Default. Use Proxy only
  where client or network constraints prevent Redirect. Through a private
  endpoint, Redirect needs ports 1433 to 65535 open from client networks to the
  private endpoint. Proxy needs only 1433. Meet the
  [Redirect prerequisites](https://learn.microsoft.com/en-us/azure/azure-sql/database/private-endpoint-overview#use-redirect-connection-policy-with-private-endpoints)
  first
  ([connection policy](https://learn.microsoft.com/en-us/azure/azure-sql/database/connectivity-connection-policy)).
- **TLS:** set minimum TLS 1.2. After you enforce a version, you cannot revert
  to the default setting.
- **Auditing:** turn on
  [auditing](https://learn.microsoft.com/en-us/azure/azure-sql/database/auditing-overview).
  See [auditing and alerts](#auditing-and-alerts).
- **Zone redundancy** (copies in separate datacentre zones): enable it for
  production unless the region or tier cannot, or the business owner records
  that it is not needed. General Purpose and Business
  Critical can enable it later, with a brief disconnect
  ([enable zone redundancy](https://learn.microsoft.com/en-us/azure/azure-sql/database/enable-zone-redundancy)).
  Hyperscale sets it only at creation. It then needs at least one high
  availability replica and zone-redundant backup storage (ZRS or GZRS)
  ([zone redundancy](https://learn.microsoft.com/en-us/azure/azure-sql/database/high-availability-sla-local-zone-redundancy#hyperscale-service-tier)).

### SQL Database Hyperscale

Hyperscale is a SQL Database tier, not a Managed Instance tier.

**Decide:**

- whether to accept the one-way move. A Hyperscale database cannot be restored
  as a non-Hyperscale database, or the reverse.
- backup storage redundancy and zone redundancy, before creation
- how many replicas (extra copies): 0 to 4 high availability replicas and up to
  30 named replicas (separate read copies). Each replica is charged. Zone
  redundancy needs at least one high availability replica.
- whether Managed Instance fits better, given compatibility, jobs and
  cross-database dependencies.

Hyperscale may solve a capacity need at the cost of a different compatibility
and operations boundary. Extra replicas and capacity add cost.

**Configure:** the platform team configures database, networking and protection
as above. The consumer owns schema, transactions and testing.

**Test before you commit:**

- migration paths and other limitations. For example, `DBCC CHECKDB` is not
  supported.
- consistency, write throughput, recovery, failover and cost against the
  workload.

Hyperscale uses a separate compute, page server and log architecture. Page
servers serve and update the data pages. The data files are kept in Azure
Storage
([Hyperscale availability](https://learn.microsoft.com/en-us/azure/azure-sql/database/high-availability-sla-local-zone-redundancy#hyperscale-service-tier)).
The rest of that architecture is unverified here
([Hyperscale overview](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale)).

## SQL Managed Instance

**Decide:**

- Service tier: General Purpose, Next-gen General Purpose or Business Critical.
  Compare availability, readable secondary, backup retention and recovery.
- Update policy: see [leaving Managed Instance](#leaving-managed-instance).
- Subnet size: see [scaling and capacity](#scaling-and-capacity).
- Redundancy: local redundancy is the default. Zone redundancy must be enabled.
  Plan failover groups or geo-restore for regional recovery.

**Configure** the network as its own topology. Do not assume SQL Database
private endpoint behaviour. Plan the VNet, subnet, DNS, routing, management
dependencies and client connectivity. See the
[connectivity architecture](https://learn.microsoft.com/azure/azure-sql/managed-instance/connectivity-architecture-overview)
and [overview](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview).

- Give the instance a dedicated subnet delegated to
  `Microsoft.Sql/managedInstances`, with at least 32 addresses, a network
  security group and a route table.
- Use the default VNet-local endpoint on port 1433.
- Keep the public endpoint (port 3342) off under GR-001 unless an exception is
  approved. Do not leave a network security group rule open for it.
- Use private endpoints only for client traffic. They do not carry failover
  group or Managed Instance link replication.
- Do not use virtual network encryption or NAT gateway. They are not supported.
- Avoid IPv6. A dual-stack (IPv4 and IPv6) deployment is expected to fail. IPv6
  prefixes in network security groups or routes make the instance unavailable.
- Check Azure Policy deny rules and DNS overrides against the service's
  requirements.
- Set Microsoft Entra-only authentication and auditing, as for SQL Database.
  Minimum TLS 1.2 is currently enforced for Managed Instance.
- With Entra-only authentication, transactional replication, SQL Insights
  (preview) and `EXEC AS` for group members are not supported. Members of an
  Entra group cannot own SQL Agent jobs.

**Test:**

- SQL Server compatibility and database dependencies.
- Every SQL Agent job step you need, including operating system command
  (CmdExec) and PowerShell steps. Microsoft pages conflict: the
  [T-SQL differences](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server)
  page says command shell is not yet supported. The
  [job automation](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/job-automation-managed-instance)
  page lists these step types. PowerShell Core is not supported.
- Restore and failover.

Microsoft operates the managed service. The platform team configures the
instance and access. The consumer owns jobs, data and compatibility tests.

Terraform: an Azure Verified Module,
[avm-res-sql-managedinstance](https://registry.terraform.io/modules/Azure/avm-res-sql-managedinstance/azurerm/latest),
exists. This repository does not implement it.

### Leaving Managed Instance

Do not assume a way back to SQL Server. It depends on the instance update policy
and the encryption key choice, and it expires.

**Update policy**
([update policy](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/update-policy),
[restore to SQL Server](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/restore-database-to-sql-server)):

- Native backups restore only to Managed Instance, or to SQL Server 2022 or 2025
  under the matching update policy.
- Moving from the 2022 policy to 2025 permanently removes restore to 2022.
- The Always-up-to-date policy removes restore to SQL Server 2022 and 2025, and
  cannot be reversed.
- Each restore path lasts only until that SQL Server version leaves mainstream
  support. Instances then move automatically to the policy for the latest major
  release, even if you set the policy explicitly.
- SQL Server 2022 mainstream support ends on
  [11 January 2028](https://learn.microsoft.com/en-us/lifecycle/products/sql-server-2022)
  (Pacific Time). Review the exit plan well before then. The 2025 end date was
  not checked.
- The default policy differs by tool and API version. Set the policy explicitly
  in deployment templates.
- Microsoft recommends Always-up-to-date unless you rely on a version-specific
  feature. Choose it only if you do not need the SQL Server exit.
- Instances in a failover group need matching policies.

**Encryption.** Transparent data encryption (TDE) encrypts the stored database
and backups.

- `BACKUP DATABASE ... WITH COPY_ONLY` cannot run on a database encrypted with
  service-managed TDE (Microsoft holds the key)
  ([T-SQL differences](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server)).
- A database with service-managed TDE cannot be restored to SQL Server.
- If you need a native-backup exit, we recommend customer-managed TDE keys or
  another tested export path.
- With customer-managed keys, the target SQL Server must also reach the same key
  through the SQL Server Connector for Azure Key Vault. Include this in the
  restore test.

Microsoft pages conflict: the T-SQL differences page names SQL Server 2022 only,
unlike the overview. Test a restore to your target before you rely on it,
especially SQL Server 2025.

## Security and threat model

Assets include database contents, administrative identities, credentials, keys,
backups and telemetry. Trust crossings are client-to-service,
operator-to-management and platform-to-external services. A formal threat model
and residual-risk acceptance are missing. The security owner leads this.

| Risk | Requirements and controls | Mitigation and responsible owner | Tests, evidence and residual risk |
| --- | --- | --- | --- |
| SQL-RISK-001: unauthorised or cross-consumer access | SQL-REQ-002. GR-001/002. | Separate privileges and isolation boundaries. Audit access and alert on privilege changes. Platform and security. | Allowed and denied access and isolation tests absent. Compromised identities and configuration drift remain. Owner and acceptance unverified. |
| SQL-RISK-002: interception or credential exposure | SQL-REQ-002. GR-002. | TLS 1.2 or later, Entra authentication and a managed secret only for an approved fallback. Identity and security. | Client, TLS and credential rotation tests absent. Unsupported clients and stolen credentials remain. Acceptance unverified. |
| SQL-RISK-003: deletion, corruption or key loss | SQL-REQ-003. GR-002. | [Delete protection](#delete-protection), long-term retention, key protection and an independent recovery procedure. Platform and data owner. | Restore and key recovery tests absent. Data loss remains. Risk owner and acceptance unverified. |
| SQL-RISK-004: shared capacity exhaustion | SQL-REQ-004/005. GR-003 for cost metadata only. | Define isolation, capacity alerts and budgets. Platform and finance. | Load and incident tests absent. Contention and unexpected cost remain. Acceptance unverified. |

### Delete protection

**Warning:** deleting a SQL Database logical server also deletes all its
databases. Unless soft delete retention (preview) applies, you cannot restore
the server, or its databases from point-in-time restore backups. Long-term
retention backups survive
([recovery using backups](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups)).

Soft delete retention lets you
[restore a deleted logical server](https://learn.microsoft.com/en-us/azure/azure-sql/database/deleted-logical-server-restore).
This capability is in **preview**.

- Set retention from 0 to 7 days. Zero disables the feature.
  Retrieved [view-specific guidance](https://learn.microsoft.com/en-us/azure/azure-sql/database/deleted-logical-server-restore?view=azuresql) says automatic seven-day retention starts after 90 days.
  Another [retrieved variant](https://learn.microsoft.com/en-us/azure/azure-sql/database/deleted-logical-server-restore) says two years, with younger servers disabled by default.
  These primary-source variants conflicted during the 13 December 2026 review.
  Configure seven days explicitly and verify the actual setting before relying on recovery. Resolve the default with Microsoft before depending on automatic retention.
- Restore the server within that period, with the SQL Server Contributor role.
  Then restore each database within its backup retention yourself. Microsoft
  pages conflict: the recovery using backups page says a deleted server and its
  point-in-time restore backups cannot be restored. Test on a non-production
  server before you rely on it.
- Stop if the built-in Azure Policy for Microsoft Entra-only authentication blocks the restore.
  Ask the policy owner for an authorised recovery path. Keep the policy in place during the exercise.
- Deletion drops failover groups, geo-replication links, server DNS aliases,
  private endpoint connections, firewall rules, elastic job agents, the server
  identity in Microsoft Entra ID, managed identities and encryption key settings
  (including customer-managed keys). It also drops any Data Sync groups and
  Synapse workspace link. Reconfigure what you need after the restore.
- To delete a server permanently, set the period to 0 before you delete it.

**Warning:** deleting a managed instance deletes all its databases, and the
instance cannot be restored. Long-term retention backups survive. After an
unintended deletion, contact Microsoft Support within 5 days to ask for a
[database restore](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/recovery-using-backups).
It needs an existing instance of matching tier and equal or higher size. It
restores user databases only, and customer-managed keys must be available. Do
not plan on this as a recovery method.

Long-term retention (LTR) keeps full backups beyond the point-in-time window,
for up to 10 years. It is off until you set it.

1. The data owner decides the retention period. Your organisation supplies it.
2. The platform team sets the
   [long-term retention policy](https://learn.microsoft.com/en-us/azure/azure-sql/database/long-term-retention-overview).
3. Confirm that a backup appears in the list. The first can take up to 7 days.
   Policy changes apply only to future backups.
4. Put a `CanNotDelete`
   [resource lock](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
   on each logical server and managed instance. The
   [standard](../../standards/azure-sql.md) (SQL-STD-011) requires it at least
   on production ones.

A lock covers only Azure management operations. It does **not**
stop data deletion or `DROP DATABASE` sent to the database. Restrict drop and
delete permissions in the database separately, and rely on tested restore. For
Managed Instance, locks on its VNet, resource group or subscription might
interfere with the service.

### Customer-managed keys

A customer-managed key is a TDE key that you hold in Azure Key Vault. Use one
only where a documented regulatory, contractual or risk requirement calls for it
([GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md)). A tested
need for a native-backup exit is a case to document.

**Warning:** losing the key, or an old version that a backup depends on, can
make databases and backups unrecoverable.

Before you use one
([TDE with your own key](https://learn.microsoft.com/en-us/azure/azure-sql/database/transparent-data-encryption-byok-overview)):

- Document key ownership, access, rotation, recovery and availability duties.
- Turn on soft delete and purge protection for the vault, and lock the vault.
- Give least-privilege access to the key.
- Keep every key version for as long as any backup needs it. Old backups are not
  re-encrypted. Keep the keys even after you switch back to service-managed TDE.
- Back up the keys.
- Give restore targets and failover secondaries access to the same keys.
- Alert on loss of key access. Connections can be denied within about 10
  minutes. If access is not restored within 30 minutes, the database does not
  recover automatically, and some settings can be lost.
- Test a restore that proves the target can use the key.

### Auditing and alerts

Turn on auditing for every database
([SQL Database](https://learn.microsoft.com/en-us/azure/azure-sql/database/auditing-overview),
[Managed Instance](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/auditing-configure)).

- Send logs to a storage account, Log Analytics or Event Hubs that database
  administrators cannot alter. SQL Database auditing supports immutable storage.
- Your organisation supplies the retention period and the log owner.
- Alert on privilege and configuration changes, and on failed access. These
  alerts are a recommendation and are not tested.
- Check Microsoft Entra sign-in logs too. Failed Entra logins do not appear in
  the SQL Database audit log.
- Under very high activity or network load, auditing for SQL Database and
  Managed Instance might not record every event.
- Turn on Microsoft Defender for SQL, as the
  [standard](../../standards/azure-sql.md) requires.

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| SQL-REQ-001–006 | [SQL Database pattern](../../patterns/data/azuresql-standard.md) in the [pattern catalogue](../../pattern-catalogue.md#data-azuresql-standard). Guidance. | One zone-redundant General Purpose database with Proxy. Document workload measurements and constraints before departing from the Hyperscale and Redirect recommendations. Hyperscale and Managed Instance need separate implementations. |

## Well-Architected Framework and evidence

This is a platform view of the Well-Architected Framework (WAF), not a
certification. SQL-SRC-002 supports only the service-family distinction. Other
product statements cite their pages inline. Azure tests remain open.
[WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
are linked for context, opened and checked 2026-12-08. Microsoft publishes WAF
service guides for
[SQL Database](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-sql-database)
and
[Managed Instance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-sql-managed-instance).

| Pillar | Requirements, decisions and evidence | Checks, trade-off or gap |
| --- | --- | --- |
| Reliability | SQL-REQ-003, SQL-DEC-003. Restore evidence absent. | Test tier-specific failover and independent restore. Verify region support. Higher protection costs more. |
| Security | SQL-REQ-002, SQL-DEC-002. GR-001/002. | Test connectivity, permissions and TLS for instance and database. Network, identity and key dependencies add complexity. Threat review absent. |
| Cost Optimization | SQL-REQ-004, SQL-DEC-004. GR-003. | Compare tier, replica, retention and licence costs. Usage, licence position, allocation and tier prices unverified. Lower cost can constrain capacity. |
| Operational Excellence | SQL-REQ-005/006, SQL-DEC-005. | Test SQL Agent jobs, maintenance, alerting and recovery ownership. Confirm owners and agree separate procedures for Managed Instance. Shared operations add coordination. |
| Performance Efficiency | SQL-REQ-004, SQL-DEC-004. | Benchmark concurrency, input and output, storage growth and replica lag. Load tests missing. Extra capacity may increase cost. |

### Cost drivers

All prices are unverified. Estimate them for your region and agreement.

| Driver | SQL Database | Managed Instance |
| --- | --- | --- |
| Compute | Tier, hardware and vCores | Tier, hardware and vCores |
| Storage | Reserved storage. Hyperscale charges for allocated storage. | Instance storage |
| Backups | Backup storage, redundancy and LTR | Backup storage, redundancy and LTR. Deleted database backups are billed until removed or expired. |
| Extra copies | Each Hyperscale replica, and any failover secondary | Any failover secondary |
| Licence and commitment | Licence terms and reservations. See [Azure Hybrid Benefit](#act-now-azure-hybrid-benefit). | Licence terms and reservations |

### Scaling and capacity

| Limit or behaviour | SQL Database | Managed Instance |
| --- | --- | --- |
| Maximum size | See the [tier table](#sql-database) | Storage depends on vCores. See [resource limits](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/resource-limits). |
| Databases | Logical server limits not checked | Up to 100 user databases (General Purpose and Business Critical), 500 (Next-gen General Purpose) |
| Quota | Not checked | vCore quota applies per region and hardware generation |
| Scaling disruption | Expect a brief disconnect when enabling zone redundancy. Other scaling behaviour not checked. | Failover at the end: instance unavailable up to 20 seconds (Business Critical) or 2 minutes (General Purpose and Next-gen General Purpose). On Next-gen General Purpose, updates that reattach databases (such as scaling vCores or memory, or changing hardware or the maintenance window) can delay some databases. Database failover grows with the number of databases, up to 10 minutes. |

Managed Instance
[operation times](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/management-operations-duration)
can be long. Microsoft reports 95% of creations within 30 minutes, or 4 hours
for zone-redundant. It reports 95% of General Purpose vCore changes within 60
minutes. Business Critical changes also copy data, at about 220 GB an hour.

Size the subnet before you create it, because you cannot resize it while it is
in use. The minimum is 32 addresses (`/27`). Microsoft gives the formula
`5 + (gp * 4) + (bc * 10) + (bc_zr * 2) + (vmg * 8)`. Scaling temporarily
doubles an instance's addresses. Use the
[subnet sizing page](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/vnet-subnet-determine-size)
to define each term and add room for growth.

## Operating model and consumer lifecycle

Responsibilities are recommended, not accepted.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review variant, isolation, network, access and protection. Agree the service contract. | Provide vendor compatibility, usage, classification, region, identity and recovery needs. Test the client. | Intake and acceptance unverified. |
| Operations | Monitor health, access, capacity, cost and incidents. Coordinate maintenance, key lifecycle and restore. | Own data, application alerts and recovery validation. Enterprise teams support dependencies. | Rehearse escalation and recovery with the [SQL Database runbook](../../runbooks/azure-sql.md). |
| Change and transition | Assess engine, API, client, feature and dependency compatibility. Plan migration, communication, rollback triggers and control changes. | Test workload, data transfer and cutover. Agree the recovery point. | Baseline and migration plan missing. Destructive or incompatible changes may require restore rather than rollback. |
| Exceptions and deprecation | Record scope, rationale, risk, compensating controls, approver and review or expiry date. Recommend a notice and retirement process. | Risk owner accepts explicitly. Consumer plans migration. | No exception approval or schedule evidenced. |
| Offboarding | Revoke access. Retire only after authorised retention, export and disposal review. Before deleting a logical server or managed instance, confirm that the long-term retention backups you need exist. | Data owner confirms export, retention, deletion and obligations. | Procedure and evidence unverified. |

### Protection, restore and failover

| Setting | SQL Database | Managed Instance |
| --- | --- | --- |
| Point-in-time retention | 7 days by default. Choose 1 to 7 days on Basic, or 1 to 35 days on other tiers. | 7 days by default, 1 to 35 days (0 to 35 for deleted databases) |
| Backup storage redundancy | Geo-redundant (GRS) by default. LRS, ZRS or GZRS also offered. Hyperscale sets it only at creation. | GRS by default. Changing it affects new short-term backups and starts a failover. |
| Long-term retention | Off by default, up to 10 years | Off by default, up to 10 years. Redundancy is fixed when the policy is created. Immutability is preview. |
| Regional recovery | Failover group, or geo-restore | Failover group, or geo-restore |
| Source | [Automated backups](https://learn.microsoft.com/en-us/azure/azure-sql/database/automated-backups-overview) | [Automated backups](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/automated-backups-overview) |

LRS, ZRS, GRS and GZRS mean locally, zone, geo and geo-zone redundant storage.
Geo-restore recovers a database in another region from backups. It works only
with GRS or GZRS, and only within the same subscription. Capacity is not
guaranteed. For Managed Instance, Microsoft gives a recovery point of up to 1
hour for geo-restore.

**To restore a database** (the data owner decides the point in time):

1. Restore to a **new** database. A restore cannot overwrite an existing one. A
   [SQL Database](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups)
   point-in-time restore uses the same logical server. A
   [Managed Instance](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/recovery-using-backups)
   restore can use the same instance or another instance in the same region.
   For a target in another subscription, check the shared tenant, subscription
   type, permissions and key access before relying on recovery there.
   [Managed Instance point-in-time restore limits](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/point-in-time-restore).
2. Make sure the target can use any customer-managed key.
3. The consumer checks the data, then repoints the application.
4. Reapply tags and settings, then confirm backups and auditing are on.

You need a role such as SQL Server Contributor, or for an instance SQL Managed
Instance Contributor, or subscription owner. You cannot restore a Hyperscale
database to another tier, or the reverse.

**To fail over to another region** (the service owner decides):

1. Set up a failover group in advance
   ([SQL Database](https://learn.microsoft.com/en-us/azure/azure-sql/database/failover-group-sql-db),
   [Managed Instance](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/failover-group-sql-mi)).
   Microsoft recommends the customer-managed failover policy for SQL Database.
2. Prepare the secondary's network, authentication, keys, LTR policy and zone
   redundancy.
3. Drill with a planned failover, which loses no data.
4. In an outage, use forced failover only if you accept possible data loss.
5. Check that the application connects through the failover group listener.

Multiple secondaries for SQL Database failover groups are preview and not for
production. For Managed Instance, the group covers all user databases and an
instance can join only one group. The secondary needs matching tier, compute and
storage. `master` and `msdb` are not replicated, so copy logins and jobs.
Instance configuration, including backup redundancy and LTR, is not replicated.
The listener does not work through the public endpoint. A dropped database is
also dropped on the secondary.

## Deployment and guardrails

| Requirements | Pattern and component | Root, inputs and dependencies | Status and owner |
| --- | --- | --- | --- |
| SQL-REQ-001–006 | The [SQL Database module](../../../infra/terraform/modules/data/azure-sql/README.md) requests `GP_Gen5_2`. | The [example root](../../../infra/terraform/examples/azure-sql/README.md) pins AzureRM 4.81.0. Supply an Entra administrator, endpoint subnet, private DNS zone, workspace, retention and tags. | Engineering must confirm protected state, client access and restore results. Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md). |

### Build steps

These steps are recommended and have not been run. Your organisation supplies
region, names, tags, retention periods and owners.
The example omits long-term retention and an independent recovery copy. Resolve protection requirements before adoption.

**SQL Database:**

1. Create the logical server with a Microsoft Entra administrator and Entra-only
   authentication. Check that
   `SELECT SERVERPROPERTY('IsExternalAuthenticationOnly')` returns 1.
2. Disable public network access and set minimum TLS 1.2. Check that a
   connection from outside the private network is refused (error 47073).
3. Create the private endpoint and private DNS. Connect from the client network
   and run
   `SELECT client_net_address FROM sys.dm_exec_connections WHERE session_id = @@SPID;`.
   Check that it shows a private address.
4. Create the database with the chosen tier, zone redundancy and backup storage
   redundancy. Check each value on the created resource.
5. Turn on auditing and Defender for SQL. Check that a test sign-in appears in
   the audit log.
6. Set retention, LTR, tags, alerts and the lock. Check that the lock is
   listed on the server. Do not test it by deleting.
7. Restore the database to a new name. Check that the restore completes and the
   consumer confirms the data.

**Managed Instance:**

1. Create the delegated subnet, network security group and route table at the
   chosen size. Check that the delegation shows
   `Microsoft.Sql/managedInstances`.
2. Create the instance with the update policy set explicitly, the public
   endpoint off and a Microsoft Entra administrator. Check those values.
3. Turn on Entra-only authentication. Check that
   `SELECT SERVERPROPERTY('IsExternalAuthenticationOnly')` returns 1.
4. Connect on port 1433 from the client network. Check that a connection from the
   internet fails.
5. Turn on auditing and Defender for SQL. Check that a test sign-in appears in
   the audit log.
6. Set retention, LTR, tags, alerts and the lock. Check that the lock is
   listed on the instance. Do not test it by deleting.
7. Run every required SQL Agent job step. Restore a database to a new name and,
   if configured, drill a planned failover. Check that each succeeds.

Then record the results against the [promotion gates](#promotion-gates-and-acceptance).

### Guardrail coverage

The repository's
[guardrail coverage register](../../standards/all-resources/coverage.yaml)
records no Azure SQL Database or Managed Instance control. No control test was
run for this design.

| Requirement and guardrail | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| SQL-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): controlled paths | SQL check not found. | SQL policy and tests not found. | SQL definition and live assignment not evidenced. | Connecting-network controls may be partial. End-to-end DNS, paths and exceptions require validation. Network, security and policy owners. |
| SQL-REQ-002/003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encryption, TLS and identity | SQL check not found. | SQL policy and tests not found. | SQL definition and live assignment not evidenced. | Variant-specific configuration and key lifecycle not tested. Security and engineering. |
| SQL-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): cost tags | SQL check not found. | SQL policy and tests not found. | SQL definition and live assignment not evidenced. | Tag support, effective values and allocation unverified. Governance and engineering. |

No test command, result, revision, live assignment or enforcement evidence is
available. Coordinate control implementation with the repository owner. Manual
review is not an implemented control.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| SQL-REQ-002/005/006 | [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md), SQL-STD-007 | [GR-012 assessment definition](../../../infra/policy-as-code/azure-policy/azure-sql/GR-012-assessment.json), matching Checkov and OPA check assessment presence. Verify freshness, state and database coverage. No live assignment is established. |
| SQL-REQ-002/003 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md), [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) and [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Review Entra-only access, grants, key lifetime, audit delivery and retained recovery. Original GR-001–003 coverage gaps do not mean these requirements are absent. |
| SQL-REQ-003/005/006 | [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) and [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Verify tier/version support, approved processing and backup locations, reviewed changes and recovery dependencies. |

## Promotion gates and acceptance

The recommended gates need repository-owner agreement. All outcomes are
unverified.

| Gate | Evidence needed | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, contract, sources and gaps reviewed. | Platform architect and service owner. No acceptance evidence. |
| Architecture approval | Architecture, security threat model, trade-offs, exceptions and operational responsibilities separately accepted. | Architecture, security, engineering and operations. No acceptance evidence. |
| Deployable | Pattern, root, version compatibility, control tests, dependencies and runbooks verified. | Engineering, security and operations. No acceptance evidence. |
| Environment verification | Separately authorise and verify actual configuration, assignments, client paths and recovery. | Environment owner and operators. Unverified. Not a prerequisite for general architecture approval. |

## Validation checklist

- [ ] Agree sourced requirements, measurable criteria, contract and owners.
- [ ] Review boundaries, threat model, controls and residual risks.
- [ ] Verify variant-specific features, region, identity, networking, HA and
      recovery against primary sources.
- [ ] Verify patterns, roots, tests and guardrail lifecycle coverage.
- [ ] Exercise onboarding, operations, change, recovery and offboarding.
- [ ] Record separate gate acceptances and environment-specific evidence.

## Open items

| ID | Related IDs | Gap or action | Owner | Validation and status |
| --- | --- | --- | --- | --- |
| SQL-OPEN-001 | SQL-REQ-001–006 | Supply the programme approval record, baseline, targets, contract, acceptance criteria and accountable owners. | Programme and platform | Open. Evidence and review date unverified. |
| SQL-OPEN-002 | SQL-DEC-001–004, SQL-DEC-006 | Request evidence-verifier review of variant capabilities, authentication, private paths, tiers, regional availability, HA, restore, restrictions and migration behaviour against current Microsoft Learn. | Evidence verifier and platform | Open. No independent verification result. |
| SQL-OPEN-003 | SQL-RISK-001–004 | Complete threat model, isolation and recovery tests and residual-risk acceptance. | Security and data owners | Open. Evidence absent. |
| SQL-OPEN-004 | SQL-REQ-006 | Verify the General Purpose example and its constraints. Address the remaining variants and guardrail gaps. | Engineering and policy owners | Open. No Azure evidence. |
| SQL-OPEN-005 | SQL-REQ-005 | Agree operations, service expectations, ownership, diagrams and promotion gates. | Operations and platform | Open. Diagram rendered and reviewed in Batch 2. Operational acceptance and promotion gates remain unverified. |

## Related artefacts and sources

- [Database selection guide](../../tech-select-guide/technology-selection-guide-databases.md). Its service assertions need independent verification.
- [Azure SQL standard](../../standards/azure-sql.md).
- [SQL Database pattern](../../patterns/data/azuresql-standard.md) in the [data patterns](../../patterns/data/README.md).
- [ADR catalogue](../../standards/decisions/README.md). [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended. [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- Workload compositions and deployment evidence: not identified.
- [Azure SQL overview](https://learn.microsoft.com/en-us/azure/azure-sql/azure-sql-iaas-vs-paas-what-is-overview?view=azuresql): checked during authoring 2026-12-08, scope above.
- Selected variant sources, opened and checked 2026-12-08: [Managed Instance overview](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview), [T-SQL differences](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server), [job automation](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/job-automation-managed-instance), [Hyperscale](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale).
- [SQL-SRC-005] — [Recovery using backups](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups): effect of deleting a logical server.
- [SQL-SRC-006] — [Managed Instance update policy](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/update-policy): restore targets and defaults.
- Other pages are linked beside the statement they support.
