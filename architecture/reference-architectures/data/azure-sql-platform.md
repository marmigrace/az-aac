---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure SQL platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.1 |
| Domain | Data; networking, security, management and governance dependencies |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

The programme request identifies a shared managed database platform for
multiple workload teams (SQL-SRC-001). The recommended outcome is a reusable
service boundary for provisioning, access, protection and operation, not a
workload schema or application design. The programme is described as
approved, but the approval record, business case, baseline, target estate,
funding and service acceptance are not supplied.

## Applicability and boundaries

Consider Azure SQL Database or Azure SQL Managed Instance when the consumer's
compatibility, vendor support and operational needs fit the selected managed
service. SQL Server on Azure VMs is a separate IaaS alternative, not a managed
database variant in this platform; use the
[database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
and verify its product-specific claims. Consumers own schemas, queries,
application authorisation and workload recovery validation. The platform
recommends resource provisioning and service operations; enterprise teams
provide landing zone, identity, network, DNS and monitoring. Their readiness,
placement and owners are unverified. Shared resources do not automatically
provide tenant isolation. No current or target deployment is evidenced.

### Platform service contract

| Element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request database capacity and access; database client and Azure management interfaces, versions and eligibility remain to be agreed. | Platform and consumer roles recommended; SQL-SRC-001/002. |
| Variants and prerequisites | Database and Managed Instance are candidates, not an approved catalogue. Consumers supply compatibility, isolation, region, performance, classification, recovery and network needs. Validate feature and version combinations. | Platform, consumer, network and security; agreement unverified. |
| Service expectations | Availability, support hours, capacity, recovery point and time objectives (RPO/RTO), retention, costs and onboarding lead time are unverified. | Service and business owners to agree; no SLO evidence. |
| Ownership and boundaries | Platform manages agreed service configuration and incidents; consumer owns data and application tests; enterprise teams operate shared dependencies and Microsoft provides the selected Azure service. Exact support and escalation boundaries need agreement. | Roles and provider responsibilities unverified for the chosen variant. |

## Requirements and traceability

SQL-REQ-001–006 are design requirements derived from the request and
repository guidance, not an approved requirements baseline. Acceptance
criteria and actual consumer needs are missing.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| SQL-SRC-001 | Programme request, 2026-12-08. | Request received; separate programme approval evidence not supplied. |
| SQL-SRC-002 | [Microsoft Learn: Azure SQL overview](https://learn.microsoft.com/en-us/azure/azure-sql/azure-sql-iaas-vs-paas-what-is-overview?view=azuresql). | Checked during authoring 2026-12-08: Azure SQL includes Database, Managed Instance and SQL Server on VM; no independent verification for this design. Does not verify configuration, tiers or recovery. |
| SQL-SRC-003 | [Domain register](../../capabilities/azure-domain-register.yaml), version 1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Repository files inspected; revision unrecorded. GR-001 applies to connecting networks. |
| SQL-SRC-004 | [Template](../../../template/reference-architecture-template.md), [data patterns](../../patterns/data/README.md) and [ADR catalogue](../../adrs/README.md). | Repository files inspected; revision unrecorded. |

| ID | Requirement and source | Design, decision, pattern and guardrail trace | Acceptance and validation |
| --- | --- | --- | --- |
| SQL-REQ-001 | Offer a managed SQL service interface (SQL-SRC-001/002). | SQL-DEC-001; managed service block; data pattern missing. | Variant, interface versions and compatibility tests unverified; platform and consumer. |
| SQL-REQ-002 | Bound connectivity, access and data protection (SQL-SRC-003). | SQL-DEC-002; GR-001/002; SQL-RISK-001/002; pattern missing. | Positive and negative access, DNS, transport and encryption tests absent; security and network. |
| SQL-REQ-003 | Define availability and recovery by consumer need (SQL-SRC-001/004). | SQL-DEC-003; protection block; data pattern missing; GR-002 for encryption. | RPO/RTO, failure scenarios and restore test unverified; service and data owners. |
| SQL-REQ-004 | Plan performance, capacity and cost attribution (SQL-SRC-003/004). | SQL-DEC-004; GR-003; data pattern missing. | Load profile, limits, budgets and effective tags unverified; platform and finance. |
| SQL-REQ-005 | Define operations and consumer lifecycle (SQL-SRC-001/004). | SQL-DEC-005; operating model; no pattern. | Runbooks, support and handover unverified; operations. |
| SQL-REQ-006 | Trace implementation and controls before promotion (SQL-SRC-003/004). | SQL-DEC-005; deployment and guardrail tables; pattern missing. | Components, tests and enforcement unverified; engineering and security. |

| Record and stable ID | Version and source of truth | Provenance, downstream links and verification |
| --- | --- | --- |
| SQL-SRC-001–004, SQL-REQ-001–006, SQL-DEC-001–005 | This design, 0.1, pending owner agreement; repository revision unrecorded. | Local recommendations, not approved requirements or ADRs; platform architect to review. |
| ADR-0001, GR-001–003 | Linked repository records; revision unrecorded. | ADR-0001 is Recommended; guardrails state intent, not live enforcement. Security and network to verify applicability. |
| Pattern, deployment, tests and evidence | No SQL data pattern or component identified; versions and authoritative evidence unverified. | SQL-REQ-001–006 map to gaps below; engineering and policy owners to establish provenance and evidence. |

No shared machine-readable traceability model is evidenced. The repository
owner should confirm the canonical model and revisions; links do not establish
implementation, assignment or approval.

## Platform architecture

### Topology and flows

**Diagram placeholder:** For platform architects, create context and logical
flow views after owner agreement using the
[diagram standard](../../diagrams/README.md). Show candidate Database and
Managed Instance variants separately, consumer and operator trust boundaries,
external identity, network, DNS, monitoring and protection dependencies,
and directional data, management and telemetry flows. Label all elements
recommended or external. Editable source and rendered figures are missing; no
visual inspection has occurred.

Text view: a consumer initiates database requests through an agreed network
and identity boundary to the selected managed service. Operators initiate
management changes through a separate privileged boundary. Telemetry flows
to an external monitoring capability; protection and recovery depend on
selected service options and operating procedures. DNS, connectivity and
identity are externally provided. Regional placement and cross-region paths
are unverified. No component is asserted deployed.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Azure SQL Database or Managed Instance | Managed database capability; SQL-REQ-001/003/004. | Variant, client protocol and version compatibility, isolation and capacity choices unverified; SQL-SRC-002 establishes product distinction only. | Platform; configuration absent. |
| Identity and access | Separate administrative and consumer access; SQL-REQ-002. | GR-002 least privilege and managed identity preference where supported; database authorisation, supported authentication and secure fallback require verification. | Identity, security and platform; unverified. |
| Network and DNS | Controlled paths; SQL-REQ-002. | GR-001 and recommended [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md); verify each variant's networking and private endpoint support, DNS and public-access controls independently. | Network; no client path tests. |
| Protection and telemetry | Recovery and operations; SQL-REQ-003/005. | Protection configuration, key ownership, monitoring and alert routing depend on selected variant and enterprise services; compatibility unverified. | Platform, data protection and monitoring; evidence absent. |

### Enterprise integration

| Area | Interface, dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies placement and policy scope; platform defines resource boundaries; consumer specifies isolation and region. | Baseline and placement unverified. |
| Identity | Identity team supplies identities; platform manages privileged service access; consumer manages application identities and database grants. | Supported methods, roles and emergency access unverified. |
| Networking | Network team supplies connectivity and DNS; platform configures the service boundary; consumer tests its client. | Variant-specific paths and resolution unverified. |
| Governance | Governance owns policy scopes and exceptions; platform maintains tags; consumer supplies classification and allocation inputs. | Assignment, tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team supplies collection and routing; platform responds to service incidents; consumer owns application symptoms. | Signals, retention and escalation unverified. |

## Technical design and decisions

All decisions below are local recommendations, not accepted ADRs or Microsoft
requirements. Relevant enterprise ADR candidates and decision rights remain
unagreed.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| SQL-DEC-001 | SQL-REQ-001 | Offer separate Database and Managed Instance candidates rather than a single interchangeable SQL service; select on tested compatibility and operating boundary. VM alternative adds OS and database administration responsibilities. | Recommended; platform architect, authority unverified. |
| SQL-DEC-002 | SQL-REQ-002 | Apply GR-001/002 conditionally: controlled private path where supported, encrypted transport, least privilege and documented exceptions. Private paths add DNS and network dependencies; they do not replace authorisation. | Recommended; security and network; ADR-0001 Recommended. |
| SQL-DEC-003 | SQL-REQ-003 | Select availability and recovery options against agreed failure scenarios; independently test restore. HA is not a substitute for recovery from logical corruption. Greater protection can cost more. | Recommended; service and data protection owners unverified. |
| SQL-DEC-004 | SQL-REQ-004 | Select compute, storage and tier only after compatibility, regional availability and load testing; performance and cost compete. | Recommended; platform and finance unverified. |
| SQL-DEC-005 | SQL-REQ-005/006 | Establish support, versioned change and control evidence before promotion; avoid presenting scaffolding as a deployment. | Recommended; engineering and operations unverified. |

### Alternatives and variants

| Variant | IDs | Fit, impact and verification |
| --- | --- | --- |
| Azure SQL Database | SQL-REQ-001/003/004; SQL-DEC-001/003/004 | Candidate managed database option; validate service scope, compatibility, tiers, scale, HA and recovery with current primary sources and workload tests. |
| Azure SQL Managed Instance | SQL-REQ-001/003/004; SQL-DEC-001/003/004 | Separate managed instance candidate where compatibility and operating model warrant it; validate required features, networking, tiers and recovery, not assumptions from Database. |
| SQL Server on Azure VM | SQL-REQ-001; SQL-DEC-001 | IaaS alternative outside this service, for needs that cannot fit a managed option; infrastructure and database operations differ. |
| Private or controlled public connectivity | SQL-REQ-002; SQL-DEC-002 | Private endpoint is the GR-001 default **where supported**, not a universal topology; verify each variant. Public access or unsupported private endpoints require documented, approved exception and compensating controls. |

## Security and threat model

Assets include database contents, administrative identities, credentials,
keys, backups and telemetry. Trust crossings are client-to-service,
operator-to-management and platform-to-external services. A formal threat
model and residual-risk acceptance are missing; security owner to lead.

| Risk | Requirements and controls | Mitigation and responsible owner | Tests, evidence and residual risk |
| --- | --- | --- | --- |
| SQL-RISK-001: unauthorised or cross-consumer access | SQL-REQ-002; GR-001/002 | Separate privileges and isolation boundaries; platform and security. | Allowed/denied access and isolation tests absent; compromised identities and configuration drift remain, owner and acceptance unverified. |
| SQL-RISK-002: interception or credential exposure | SQL-REQ-002; GR-002 | Approved encrypted transport, supported identity and managed secret fallback; identity and security. | Client/TLS and credential rotation tests absent; unsupported clients and stolen credentials remain, acceptance unverified. |
| SQL-RISK-003: deletion, corruption or key loss | SQL-REQ-003; GR-002 | Put a delete lock on each SQL Database logical server and set long-term retention (see below); agree protection, key ownership and independent recovery procedure; platform and data owner. | Restore and key recovery tests absent; data loss remains, risk owner and acceptance unverified. |
| SQL-RISK-004: shared capacity exhaustion | SQL-REQ-004/005; GR-003 for cost metadata only | Define isolation, capacity alerts and budgets; platform and finance. | Load and incident tests absent; contention and unexpected cost remain, acceptance unverified. |

**Warning:** deleting a SQL Database logical server also deletes all its
databases and their point-in-time restore backups. Neither the server nor those
databases can be restored from them. Long-term retention backups survive
([recovery using backups](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups)).

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| SQL-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable. | No SQL golden component, supported parameters or variants; architecture and engineering to define and verify one. Network, identity and protection remain external dependencies. |

## Well-Architected Framework and evidence

Platform lens, not certification. SQL-SRC-002 supports the service-family
distinction only; tier, private access, HA and recovery behaviour remains
unverified. [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
are linked for context, opened and checked 2026-12-08.

| Pillar | Requirements, decisions and evidence | Trade-off or gap and service guidance |
| --- | --- | --- |
| Reliability | SQL-REQ-003, SQL-DEC-003; restore evidence absent. | Failure scenarios, tier and region support need primary-source and recovery verification; higher protection costs more. No SQL service guide identified. |
| Security | SQL-REQ-002, SQL-DEC-002; GR-001/002. | Network, identity and key dependencies add complexity; threat review and tests absent. |
| Cost Optimization | SQL-REQ-004, SQL-DEC-004; GR-003. | Usage, licence position, allocation and tier prices unverified; lower cost can constrain capacity. |
| Operational Excellence | SQL-REQ-005/006, SQL-DEC-005. | Runbooks, alerting, maintenance and ownership missing; shared operations add coordination. |
| Performance Efficiency | SQL-REQ-004, SQL-DEC-004. | Workload concurrency, limits and load tests missing; extra capacity may increase cost. |

## Operating model and consumer lifecycle

Responsibilities are recommended, not accepted.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review variant, isolation, network, access and protection; agree service contract. | Provide vendor compatibility, usage, classification, region, identity and recovery needs; test client. | Intake and acceptance unverified. |
| Operations | Monitor health, access, capacity, cost and incidents; coordinate maintenance, key lifecycle and restore. | Own data, application alerts and recovery validation; enterprise teams support dependencies. | Runbooks, escalation and recovery exercises missing. |
| Change and transition | Assess engine, API, client, feature and dependency compatibility; plan migration, communication, rollback triggers and control changes. | Test workload, data transfer and cutover; agree recovery point. | Baseline and migration plan missing; destructive or incompatible changes may require restore rather than rollback. |
| Exceptions and deprecation | Record scope, rationale, risk, compensating controls, approver and review/expiry; recommend notice and retirement process. | Risk owner accepts explicitly; consumer plans migration. | No exception approval or schedule evidenced. |
| Offboarding | Revoke access and retire only after authorised retention, export and disposal review. Before deleting a logical server, confirm the long-term retention backups you need exist. | Data owner confirms export, retention, deletion and obligations. | Procedure and evidence unverified. |

## Deployment and guardrails

| Requirements | Pattern and component | Root, inputs and dependencies | Status and owner |
| --- | --- | --- | --- |
| SQL-REQ-001–006 | SQL data pattern and component missing. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding, not a deployable SQL root. No SQL Terragrunt entrypoint identified. State/backend ownership, provider versions, variant, identity, network, protection and operator inputs unverified. | No deployment or test evidence; engineering to coordinate. Modules stay flat; cross-domain composition belongs in the reference landing zone. |

The inspected policy inventory contains ACR and VNet resource-specific
controls, not SQL database controls. None establishes SQL coverage; no
control test was run for this design.

| Requirement and guardrail | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| SQL-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md): controlled paths | SQL check not found. | SQL policy and tests not found. | SQL definition and live assignment not evidenced. | Connecting-network controls may be partial; end-to-end DNS, paths and exceptions require validation. Network, security and policy owners. |
| SQL-REQ-002/003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption, TLS and identity | SQL check not found. | SQL policy and tests not found. | SQL definition and live assignment not evidenced. | Variant-specific configuration and key lifecycle unverified; security and engineering. |
| SQL-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): cost tags | SQL check not found. | SQL policy and tests not found. | SQL definition and live assignment not evidenced. | Tag support, effective values and allocation unverified; governance and engineering. |

No test command, result, revision, live assignment or enforcement evidence
is available. Coordinate control implementation with the repository owner;
manual review is not an implemented control.

## Promotion gates and acceptance

Recommended gates require repository-owner agreement; all outcomes unverified.

| Gate | Evidence needed | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, contract, sources and gaps reviewed. | Platform architect and service owner; no acceptance evidence. |
| Architecture approval | Architecture, security threat model, trade-offs, exceptions and operational responsibilities separately accepted. | Architecture, security, engineering and operations; no acceptance evidence. |
| Deployable | Pattern, root, version compatibility, control tests, dependencies and runbooks verified. | Engineering, security and operations; no acceptance evidence. |
| Environment verification | Separately authorise and verify actual configuration, assignments, client paths and recovery. | Environment owner and operators; unverified, not a prerequisite for general architecture approval. |

## Validation checklist

Drafting check, 2026-12-08: manually matched the local Markdown link targets
in this and the data index to repository files, and checked the
template headings. No automated link checker, control tests, independent
source verification or Azure validation was run; revision unrecorded.

- [ ] Agree sourced requirements, measurable criteria, contract and owners.
- [ ] Review boundaries, threat model, controls and residual risks.
- [ ] Verify variant-specific features, region, identity, networking, HA and recovery against primary sources.
- [ ] Verify patterns, roots, tests and guardrail lifecycle coverage.
- [ ] Exercise onboarding, operations, change, recovery and offboarding.
- [ ] Record separate gate acceptances and environment-specific evidence.

## Open items

| ID | Related IDs | Gap or action | Owner | Validation and status |
| --- | --- | --- | --- | --- |
| SQL-OPEN-001 | SQL-REQ-001–006 | Confirm programme approval record, baseline, targets, contract, acceptance criteria and accountable owners. | Programme and platform | Open; evidence and review date unverified. |
| SQL-OPEN-002 | SQL-DEC-001–004 | Request evidence-verifier review of variant capabilities, authentication, private paths, tiers, regional availability, HA and restore against current Microsoft Learn. | Evidence verifier and platform | Open; no independent verification result. |
| SQL-OPEN-003 | SQL-RISK-001–004 | Complete threat model, isolation and recovery tests and residual-risk acceptance. | Security and data owners | Open; evidence absent. |
| SQL-OPEN-004 | SQL-REQ-006 | Develop pattern, deployment root and guardrail lifecycle coverage through responsible owners. | Engineering and policy owners | Open; evidence absent. |
| SQL-OPEN-005 | SQL-REQ-005 | Agree operations, service expectations, ownership, diagrams and promotion gates. | Operations and platform | Open; no acceptance or rendered figure. |

## Related artefacts and sources

- [Database selection guide](../../tech-select-guide/technology-selection-guide-databases.md); its service assertions need independent verification.
- [Data patterns](../../patterns/data/README.md); no SQL pattern. [Service guides](../../service-guides/README.md); no SQL guide identified.
- [ADR catalogue](../../adrs/README.md); [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- Workload compositions and deployment evidence: not identified.
- [Azure SQL overview](https://learn.microsoft.com/en-us/azure/azure-sql/azure-sql-iaas-vs-paas-what-is-overview?view=azuresql): checked during authoring 2026-12-08, scope above.
- Selected variant sources, opened and checked 2026-12-08: [Managed Instance overview](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview), [T-SQL differences](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server), [job automation](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/job-automation-managed-instance), [Hyperscale](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale).
- [SQL-SRC-005] — [Recovery using backups](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups): effect of deleting a logical server.
- [SQL-SRC-006] — [Managed Instance update policy](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/update-policy): restore targets and defaults.

## Selected variants: Managed Instance and SQL Database Hyperscale

The 2026-12-08 request and [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
select SQL Managed Instance and the SQL Database Hyperscale exception
candidate for deeper coverage, not approval. SQL-REQ-001–006, the service
contract, threats, guardrail gaps and gates above apply. SQL-DEC-006 below is
recommended; acceptance criteria, workload objectives and product behaviour
remain unverified. Confirm current service and region support before design.

| Variant | Service-specific design and boundaries |
| --- | --- |
| Managed Instance | Inventory SQL Server compatibility, database dependencies and SQL Agent job steps; test each required step, including PowerShell because Microsoft pages conflict on PowerShell job steps ([T-SQL differences](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server), [job automation](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/job-automation-managed-instance)). Plan VNet/subnet, DNS, routing, management dependencies and client connectivity as a distinct instance topology rather than assuming SQL Database private-endpoint behaviour. Compare service tiers for availability, readable secondary, backup retention and recovery; test restore and failover. Microsoft operates the managed service; platform configures the instance and access, consumer owns jobs, data and compatibility tests. [Overview](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview). |
| SQL Database Hyperscale | Assess the Hyperscale tier when storage or scale needs justify an exception; it is a SQL Database variant, not a Managed Instance tier. Microsoft calls Hyperscale the recommended and default tier for new OLTP and HTAP workloads. Treating it as an exception is therefore a recommended repository deviation that needs an owner rationale; none is recorded. Evaluate compute, page-server/log architecture (detail unverified), replicas, backup/restore and failover choices against workload consistency, write throughput, recovery and cost. Treat the move to Hyperscale as one-way: only a database previously migrated to Hyperscale can reverse migrate, to General Purpose, within 45 days of the original migration. A Hyperscale database cannot be restored as a non-Hyperscale database. Validate migration paths and other limitations before committing; compare Managed Instance compatibility, jobs and cross-database dependencies. Platform configures database, networking and protection; consumer owns schema, transactions and testing. [Hyperscale overview](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale). |

SQL-DEC-006, SQL-REQ-001–004: select only after vendor compatibility,
feature inventory, network-mode, region, licensing, failover and restore
tests. Hyperscale may solve a capacity need at the cost of a different
compatibility and operations boundary; extra replicas and capacity add cost.
No variant or exception is accepted. Cost warning: existing Hyperscale single
databases with provisioned compute can use Azure Hybrid Benefit on compute only
until December 2026 ([Hyperscale overview](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale));
budget for the change. The citations above were opened and checked 2026-12-08:
apart from the Hyperscale positioning, reversal limits and Azure Hybrid Benefit
date, and the PowerShell page conflict, treat product claims in this section as
**unverified** and request
evidence-verifier review under SQL-OPEN-002, including current restrictions
and migration/restore behaviour.

For the diagram placeholder show separate instance/subnet and Hyperscale
database/replica variants, client and admin paths, DNS, monitoring and
recovery flows; do not imply shared topology. Pillar-specific checks:
**Reliability** test tier-specific failover and independent restore;
**Security** test instance and database connectivity, permissions and TLS;
**Cost Optimization** compare tier, replica, retention and licence costs;
**Operational Excellence** test Agent jobs, maintenance, alerting and
recovery ownership; **Performance Efficiency** benchmark concurrency, IO,
storage growth and replica lag. Existing SQL-OPEN-003–005 cover threat,
control lifecycle, diagrams, operations and gate evidence; no implementation,
test or approval is established.

## SQL Managed Instance

These points were checked 2026-12-08 against the
[overview](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview)
and [connectivity architecture](https://learn.microsoft.com/azure/azure-sql/managed-instance/connectivity-architecture-overview).
They narrow the unverified statement above for these points only.

- **Network:** the instance needs a subnet delegated to
  `Microsoft.Sql/managedInstances`, with at least 32 addresses, a network
  security group and a route table. The default endpoint is VNet-local on port
  1433. A public endpoint (port 3342) is optional; keep it off under GR-001
  unless an exception is approved. Private endpoints carry client traffic only,
  not failover group or Managed Instance link replication.
- **Constraints:** virtual network encryption and NAT gateway are not
  supported, and IPv6 configurations can fail or make the instance unavailable.
  Check Azure Policy deny rules and DNS overrides against the service's
  requirements.
- **Tiers and availability:** General Purpose and Business Critical. Local
  redundancy is the default; zone redundancy must be enabled. Plan failover
  groups or geo-restore for regional recovery.
- **Exit:** do not assume a way back to SQL Server. It depends on the instance
  update policy and the encryption key choice.
  - Native backups restore only to Managed Instance, or to SQL Server 2022 or
    2025 under the matching
    [update policy](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/update-policy).
    The Always-up-to-date policy removes restore to SQL Server 2022 and 2025,
    and cannot be reversed.
  - The default policy differs by tool and API version. Set the policy
    explicitly in deployment templates.
  - `BACKUP DATABASE ... WITH COPY_ONLY` cannot run on a database encrypted
    with service-managed transparent data encryption (TDE)
    ([T-SQL differences](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server)).
    If you need a native-backup exit, we recommend customer-managed TDE keys or
    another tested export path.
  - Microsoft pages conflict: the T-SQL differences page names SQL Server 2022
    only, unlike the overview. Test a restore to your target before relying on
    it, especially SQL Server 2025.

Terraform: an Azure Verified Module,
[avm-res-sql-managedinstance](https://registry.terraform.io/modules/Azure/avm-res-sql-managedinstance/azurerm/latest),
exists. This repository does not implement it.
