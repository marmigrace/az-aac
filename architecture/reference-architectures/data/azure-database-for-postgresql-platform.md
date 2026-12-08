---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Database for PostgreSQL platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.1 |
| Domain | Data; networking, security, management and governance dependencies |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

The programme request identifies a shared managed PostgreSQL platform for
multiple workload teams (PG-SRC-001). The recommended outcome is a reusable
service boundary for provisioning, access, protection and operation, not a
workload data model. The programme is described as approved, but the
approval record, business case, baseline, target estate, funding and service
acceptance are not supplied.

## Applicability and boundaries

Consider Azure Database for PostgreSQL flexible server when supported
PostgreSQL versions, extensions, clients and vendor requirements fit the
consumer. Verify each combination before onboarding. Use the
[database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
to compare alternatives; its specific feature claims require independent
verification. Self-managed PostgreSQL, workload schema, queries and
application architecture are outside scope. Consumers own data and workload
recovery validation. Platform operations and enterprise identity, network,
DNS, landing-zone and monitoring services are recommended dependencies, not
evidenced services. Shared server placement does not itself isolate consumers;
no baseline or target deployment is evidenced.

### Platform service contract

| Element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request managed PostgreSQL capacity and access; client, engine and Azure management interface versions and eligibility remain to be agreed. | Platform and consumer roles recommended; PG-SRC-001/002. |
| Variants and prerequisites | Flexible server is the candidate service; version, extensions, network mode, capacity, availability and recovery variants are not an approved catalogue. Consumers provide compatibility, classification, isolation, region, usage and recovery needs. | Platform, consumer, network and security; agreement unverified. |
| Service expectations | Availability, support hours, capacity, RPO/RTO, retention, costs and onboarding lead time are unverified. | Service and business owners to agree; no SLO evidence. |
| Ownership and boundaries | Platform recommends service configuration and incident management; consumer owns data, database permissions and application tests; enterprise teams operate shared dependencies and Microsoft provides the selected Azure service. | Responsibility and escalation agreement unverified. |

## Requirements and traceability

PG-REQ-001–006 are design requirements derived from the request and
repository guidance, not an approved requirements baseline. Acceptance
criteria and actual consumer needs are missing.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| PG-SRC-001 | Programme request, 2026-12-08. | Request received; separate programme approval evidence not supplied. |
| PG-SRC-002 | [Microsoft Learn: Azure Database for PostgreSQL overview](https://learn.microsoft.com/en-us/azure/postgresql/overview). | Checked during authoring 2026-12-08: managed PostgreSQL flexible server; no independent verification for this design. Does not verify versions, network modes, tiers or recovery. |
| PG-SRC-003 | [Domain register](../../capabilities/azure-domain-register.yaml), version 1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Repository files inspected; revision unrecorded. GR-001 applies to connecting networks. |
| PG-SRC-004 | [Template](../../../template/reference-architecture-template.md), [data patterns](../../patterns/data/README.md) and [ADR catalogue](../../adrs/README.md). | Repository files inspected; revision unrecorded. |

| ID | Requirement and source | Design, decision, pattern and guardrail trace | Acceptance and validation |
| --- | --- | --- | --- |
| PG-REQ-001 | Offer a managed PostgreSQL service interface (PG-SRC-001/002). | PG-DEC-001; flexible server block; [pattern](../../patterns/data/private-postgresql-flexible-server.md): guidance; module exists, no automated policy checks. | Engine, extension and client compatibility tests unverified; platform and consumer. |
| PG-REQ-002 | Bound connectivity, access and data protection (PG-SRC-003). | PG-DEC-002; GR-001/002; PG-RISK-001/002; [pattern](../../patterns/data/private-postgresql-flexible-server.md): guidance; module exists, no automated policy checks. | Positive and negative access, DNS, transport and encryption tests absent; security and network. |
| PG-REQ-003 | Define availability and recovery by consumer need (PG-SRC-001/004). | PG-DEC-003; protection block; [pattern](../../patterns/data/private-postgresql-flexible-server.md): guidance; module exists, no automated policy checks; GR-002 for encryption. | RPO/RTO, failure scenarios and restore test unverified; service and data owners. |
| PG-REQ-004 | Plan performance, capacity and cost attribution (PG-SRC-003/004). | PG-DEC-004; GR-003; [pattern](../../patterns/data/private-postgresql-flexible-server.md): guidance; module exists, no automated policy checks. | Load profile, limits, budgets and effective tags unverified; platform and finance. |
| PG-REQ-005 | Define operations and consumer lifecycle (PG-SRC-001/004). | PG-DEC-005; operating model; [pattern](../../patterns/data/private-postgresql-flexible-server.md): guidance; module exists, no automated policy checks. | Runbooks, support and handover unverified; operations. |
| PG-REQ-006 | Trace implementation and controls before promotion (PG-SRC-003/004). | PG-DEC-005; deployment and guardrail tables; [pattern](../../patterns/data/private-postgresql-flexible-server.md): guidance; module exists, no automated policy checks. | Components, tests and enforcement unverified; engineering and security. |

| Record and stable ID | Version and source of truth | Provenance, downstream links and verification |
| --- | --- | --- |
| PG-SRC-001–004, PG-REQ-001–006, PG-DEC-001–005 | This design, 0.1, pending owner agreement; repository revision unrecorded. | Local recommendations, not approved requirements or ADRs; platform architect to review. |
| ADR-0001, GR-001–003 | Linked repository records; revision unrecorded. | ADR-0001 is Recommended; guardrails state intent, not live enforcement. Security and network to verify applicability. |
| Pattern, deployment, tests and evidence | A guidance-level [pattern](../../patterns/data/private-postgresql-flexible-server.md), module and single-service root exist, with mock-provider tests and no automated policy checks. PG-SRC-003 lists a different module path; authoritative evidence unverified. | PG-REQ-001–006 map to gaps below; engineering and policy owners to establish provenance and evidence. |

No shared machine-readable traceability model is evidenced. The repository
owner should confirm the canonical model and revisions; links do not establish
implementation, assignment or approval.

## Platform architecture

### Topology and flows

**Diagram placeholder:** For platform architects, create context and logical
flow views after owner agreement using the
[diagram standard](../../diagrams/README.md). Show recommended flexible server,
consumer and operator trust boundaries, external identity, network, DNS,
monitoring and protection dependencies, and directional database,
management and telemetry flows. Label variants and dependencies as recommended
or external. Editable source and rendered figures are missing; no visual
inspection has occurred.

Text view: a consumer initiates PostgreSQL requests across agreed network and
identity boundaries to the managed service. Operators initiate management
changes across a separate privileged boundary. Telemetry flows to an external
monitoring capability; recovery depends on selected service options and
operating procedures. DNS, connectivity and identity are external
dependencies. Regional placement and cross-region paths are unverified. No
component is asserted deployed.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| PostgreSQL flexible server | Managed database capability; PG-REQ-001/003/004. | PostgreSQL clients, engine versions, extensions, server isolation and capacity combinations need validation; PG-SRC-002 establishes managed service only. | Platform; a [module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md) sets a baseline configuration, not deployed. |
| Identity and access | Separate administrative and consumer access; PG-REQ-002. | GR-002 least privilege and managed identity preference where supported; database roles, supported authentication and secure fallback require verification. | Identity, security and platform; unverified. |
| Network and DNS | Controlled paths; PG-REQ-002. | GR-001 and recommended [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md); service network modes, private endpoint support, DNS and public-access controls require product-specific verification. | Network; no client path tests. |
| Protection and telemetry | Recovery and operations; PG-REQ-003/005. | Protection configuration, key ownership, monitoring and alert routing depend on selected options and enterprise services; compatibility unverified. | Platform, data protection and monitoring; evidence absent. |

### Enterprise integration

| Area | Interface, dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies placement and policy scope; platform defines server boundaries; consumer specifies isolation and region. | Baseline and placement unverified. |
| Identity | Identity team supplies identities; platform manages privileged service access; consumer manages application identities and database grants. | Supported methods, roles and emergency access unverified. |
| Networking | Network team supplies connectivity and DNS; platform configures the service boundary; consumer tests its client. | Network mode and resolution unverified. |
| Governance | Governance owns policy scopes and exceptions; platform maintains tags; consumer supplies classification and allocation inputs. | Assignment, tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team supplies collection and routing; platform responds to service incidents; consumer owns application symptoms. | Signals, retention and escalation unverified. |

## Technical design and decisions

All decisions below are local recommendations, not accepted ADRs or Microsoft
requirements. Relevant enterprise ADR candidates and decision rights remain
unagreed.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| PG-DEC-001 | PG-REQ-001 | Use flexible server as the managed service candidate; self-managed PostgreSQL is outside the platform and entails a different operating boundary. Confirm engine, extension and vendor compatibility before selection. | Recommended; platform architect, authority unverified. |
| PG-DEC-002 | PG-REQ-002 | Apply GR-001/002 conditionally: controlled private path where supported, encrypted transport, least privilege and documented exceptions. Private paths add DNS and network dependencies; they do not replace authorisation. | Recommended; security and network; ADR-0001 Recommended. |
| PG-DEC-003 | PG-REQ-003 | Select availability and recovery options against agreed failure scenarios; independently test restore. HA is not a substitute for recovery from logical corruption. Greater protection can cost more. | Recommended; service and data protection owners unverified. |
| PG-DEC-004 | PG-REQ-004 | Select compute, storage and tier only after version, regional availability and load testing; performance and cost compete. | Recommended; platform and finance unverified. |
| PG-DEC-005 | PG-REQ-005/006 | Establish support, versioned change and control evidence before promotion; avoid presenting planned components as a deployment. | Recommended; engineering and operations unverified. |

### Alternatives and variants

| Variant | IDs | Fit, impact and verification |
| --- | --- | --- |
| Flexible server with separately isolated or shared consumer resources | PG-REQ-001/002/004; PG-DEC-001/002/004 | Choose isolation after risk, cost and workload assessment; shared capacity can increase contention. Server, database and permission isolation properties require verification and testing. |
| Engine, extension and compute variants | PG-REQ-001/004; PG-DEC-001/004 | Candidate versions and tiers require current service, region, client and extension compatibility checks; no supported catalogue agreed. |
| Availability and recovery variants | PG-REQ-003; PG-DEC-003 | Select only after failure scenario, tier/region, backup, restore and recovery capabilities are verified; no HA or recovery combination is asserted supported. |
| Private or controlled public connectivity | PG-REQ-002; PG-DEC-002 | GR-001 defaults to private endpoints where supported; verify flexible server network modes and endpoint compatibility before choosing. Unsupported private endpoints or public access require an approved exception with compensating controls. |
| Self-managed PostgreSQL | PG-REQ-001; PG-DEC-001 | Alternative outside this platform if managed compatibility is insufficient; requires separate operating and security design. |

## Security and threat model

Assets include database contents, administrative identities, credentials,
keys, backups and telemetry. Trust crossings are client-to-service,
operator-to-management and platform-to-external services. A formal threat
model and residual-risk acceptance are missing; security owner to lead.

| Risk | Requirements and controls | Mitigation and responsible owner | Tests, evidence and residual risk |
| --- | --- | --- | --- |
| PG-RISK-001: unauthorised or cross-consumer access | PG-REQ-002; GR-001/002 | Separate privileges and isolation boundaries; platform and security. | Allowed/denied access and isolation tests absent; compromised identities and configuration drift remain, owner and acceptance unverified. |
| PG-RISK-002: interception or credential exposure | PG-REQ-002; GR-002 | Approved encrypted transport, supported identity and managed secret fallback; identity and security. | Client/TLS and credential rotation tests absent; unsupported clients and stolen credentials remain, acceptance unverified. |
| PG-RISK-003: deletion, corruption or key loss | PG-REQ-003; GR-002 | Agree protection, key ownership and independent recovery procedure; platform and data owner. | Restore and key recovery tests absent; data loss remains, risk owner and acceptance unverified. |
| PG-RISK-004: shared capacity exhaustion | PG-REQ-004/005; GR-003 for cost metadata only | Define isolation, capacity alerts and budgets; platform and finance. | Load and incident tests absent; contention and unexpected cost remain, acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| PG-REQ-001–006 | [Private PostgreSQL flexible server](../../patterns/data/private-postgresql-flexible-server.md), guidance; module exists, no automated policy checks. | The `postgresql-flexible-server` module exists (the register still lists `postgresql-flexible`); it is not verified in Azure. Architecture and engineering to agree variants and verify; network, identity and protection remain external dependencies. |

## Well-Architected Framework and evidence

Platform lens, not certification. PG-SRC-002 supports the basic managed
service identity only; versions, tiers, private access, HA and recovery remain
unverified. [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
are linked for context, opened and checked 2026-12-08.

| Pillar | Requirements, decisions and evidence | Trade-off or gap and service guidance |
| --- | --- | --- |
| Reliability | PG-REQ-003, PG-DEC-003; restore evidence absent. | Failure scenarios, tier and region support need primary-source and recovery verification; higher protection costs more. See the [recommendation table](../../recommendations/postgresql.md). |
| Security | PG-REQ-002, PG-DEC-002; GR-001/002. | Network, identity and key dependencies add complexity; threat review and tests absent. |
| Cost Optimization | PG-REQ-004, PG-DEC-004; GR-003. | Usage, allocation and tier prices unverified; lower cost can constrain capacity. |
| Operational Excellence | PG-REQ-005/006, PG-DEC-005. | Runbooks, alerting, maintenance and ownership missing; shared operations add coordination. The module keeps Azure's [system-managed maintenance schedule](https://learn.microsoft.com/azure/postgresql/configure-maintain/concepts-maintenance) by default; Microsoft says to use a custom schedule for production, so operators set one. |
| Performance Efficiency | PG-REQ-004, PG-DEC-004. | Workload concurrency, limits and load tests missing; extra capacity may increase cost. |

## Operating model and consumer lifecycle

Responsibilities are recommended, not accepted.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review version, extensions, isolation, network, access and protection; agree service contract. | Provide vendor compatibility, usage, classification, region, identity and recovery needs; test client. | Intake and acceptance unverified. |
| Operations | Monitor health, access, capacity, cost and incidents; coordinate maintenance, key lifecycle and restore. | Own data, application alerts and recovery validation; enterprise teams support dependencies. | Runbooks, escalation and recovery exercises missing. |
| Change and transition | Assess engine, extension, client and dependency compatibility; plan migration, communication, rollback triggers and control changes. | Test workload, data transfer and cutover; agree recovery point. | Baseline and migration plan missing; destructive or incompatible upgrades may require restore rather than rollback. |
| Exceptions and deprecation | Record scope, rationale, risk, compensating controls, approver and review/expiry; recommend notice and retirement process. | Risk owner accepts explicitly; consumer plans migration. | No exception approval or schedule evidenced. |
| Offboarding | Revoke access and retire only after authorised retention, export and disposal review. | Data owner confirms export, retention, deletion and obligations. | Procedure and evidence unverified. |

## Deployment and guardrails

| Requirements | Pattern and component | Root, inputs and dependencies | Status and owner |
| --- | --- | --- | --- |
| PG-REQ-001–006 | [Pattern](../../patterns/data/private-postgresql-flexible-server.md), guidance; [module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md) without automated policy checks. | [Single-service root](../../../infra/terraform/examples/postgresql-flexible-server/README.md); operator supplies engine version, size, storage, Entra administrator, subnet, DNS zone and tags. The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding. No PostgreSQL Terragrunt entrypoint identified. State/backend ownership unverified. | Mock-provider tests only; no deployment evidence; engineering to coordinate. Modules stay flat; cross-domain composition belongs in the reference landing zone. |

The inspected policy inventory contains ACR and VNet resource-specific
controls, not PostgreSQL database controls. None establishes PostgreSQL
coverage; no control test was run for this design.

| Requirement and guardrail | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| PG-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md): controlled paths | PostgreSQL check not found. | PostgreSQL policy and tests not found. | PostgreSQL definition and live assignment not evidenced. | Connecting-network controls may be partial; end-to-end DNS, paths and exceptions require validation. Network, security and policy owners. |
| PG-REQ-002/003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption, TLS and identity | PostgreSQL check not found. | PostgreSQL policy and tests not found. | PostgreSQL definition and live assignment not evidenced. | Service-specific configuration and key lifecycle unverified; security and engineering. |
| PG-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): cost tags | PostgreSQL check not found. | PostgreSQL policy and tests not found. | PostgreSQL definition and live assignment not evidenced. | Tag support, effective values and allocation unverified; governance and engineering. |

No control test command, result, revision, live assignment or enforcement
evidence is available. Coordinate control implementation with the repository owner;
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
- [ ] Verify versions, extensions, region, identity, networking, HA and recovery against primary sources.
- [ ] Verify patterns, roots, tests and guardrail lifecycle coverage.
- [ ] Exercise onboarding, operations, change, recovery and offboarding.
- [ ] Record separate gate acceptances and environment-specific evidence.

## Open items

| ID | Related IDs | Gap or action | Owner | Validation and status |
| --- | --- | --- | --- | --- |
| PG-OPEN-001 | PG-REQ-001–006 | Confirm programme approval record, baseline, targets, contract, acceptance criteria and accountable owners. | Programme and platform | Open; evidence and review date unverified. |
| PG-OPEN-002 | PG-DEC-001–004 | Request evidence-verifier review of engine versions, extensions, authentication, network modes, tiers, regional availability, HA and restore against current Microsoft Learn. | Evidence verifier and platform | Open; no independent verification result. |
| PG-OPEN-003 | PG-RISK-001–004 | Complete threat model, isolation and recovery tests and residual-risk acceptance. | Security and data owners | Open; evidence absent. |
| PG-OPEN-004 | PG-REQ-006 | Verify the pattern and deployment root, and develop guardrail lifecycle coverage, through responsible owners. | Engineering and policy owners | Open; evidence absent. |
| PG-OPEN-005 | PG-REQ-005 | Agree operations, service expectations, ownership, diagrams and promotion gates. | Operations and platform | Open; no acceptance or rendered figure. |

## Related artefacts and sources

- [Database selection guide](../../tech-select-guide/technology-selection-guide-databases.md); its service assertions need independent verification.
- [Private PostgreSQL pattern](../../patterns/data/private-postgresql-flexible-server.md): guidance; a module exists, with no automated policy checks. [Service guides](../../service-guides/README.md); Microsoft's [PostgreSQL service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/postgresql) is answered row by row in the [recommendation table](../../recommendations/postgresql.md).
- [ADR catalogue](../../adrs/README.md); [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- Workload compositions and deployment evidence: not identified.
- [PostgreSQL overview](https://learn.microsoft.com/en-us/azure/postgresql/overview): checked during authoring 2026-12-08, scope above.
- Selected variant sources, opened and checked 2026-12-08: [flexible server overview](https://learn.microsoft.com/azure/postgresql/flexible-server/overview), [service overview](https://learn.microsoft.com/en-us/azure/postgresql/overview), [reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-postgresql-flexible-server), [read replicas](https://learn.microsoft.com/en-us/azure/postgresql/read-replica/concepts-read-replicas), [long-term backup](https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-overview), [elastic clusters](https://learn.microsoft.com/en-us/azure/postgresql/elastic-clusters/concepts-elastic-clusters).

## Selected variants: flexible server and elastic clusters

The 2026-12-08 request and [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
select flexible server and the elastic-cluster scale-out exception candidate
for coverage, not approval. PG-REQ-001–006 and the contract, threats, controls
and gates above apply. The following PG-DEC-006 is recommended; criteria and
owners are unagreed.

| Variant | Service-specific design and boundaries |
| --- | --- |
| Flexible server | Inventory engine version, extensions and client compatibility; choose a supported network mode and resolve its DNS and subnet/private endpoint constraints before provisioning. Compare HA standby with separately operated read replicas; the standby does not serve client traffic, and neither is a backup. Use point-in-time restore for user errors ([reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-postgresql-flexible-server)). Replicas are asynchronous and backups are not taken from them ([read replicas](https://learn.microsoft.com/en-us/azure/postgresql/read-replica/concepts-read-replicas)). The Burstable tier supports neither HA nor read replicas, and new zone-redundant HA is temporarily blocked in some regions ([service overview](https://learn.microsoft.com/en-us/azure/postgresql/overview)). Agree backup retention and test restore. Long-term backup is generally available: weekly backups, restore as files, a 1 TB limit and retention up to 10 years. Version 2, with daily backups and restore as a server, is in preview. Platform configures server and recovery; consumer owns roles, schema, query and application testing. [Overview](https://learn.microsoft.com/azure/postgresql/flexible-server/overview), [backup options](https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-overview). |
| Elastic clusters | Assess scale-out only when the distribution and query model justifies it. Inventory distribution keys, cross-shard queries and transactions, extensions, connection endpoints, node capacity and operational ownership; benchmark rebalancing and skew against the workload. Check supported PostgreSQL compatibility, network access, HA, backup/restore, region and current release status independently; do not assume flexible-server features transfer unchanged. All nodes use the same compute tier, and elastic clusters are not available on Cobalt 200 Arm compute. Consumer owns data distribution and query correctness; platform recommends cluster and node operations. [Elastic clusters](https://learn.microsoft.com/azure/postgresql/elastic-clusters/concepts-elastic-clusters). |

PG-DEC-006, PG-REQ-001–004: compare a single-server operating boundary with
distributed complexity and expense before an exception is submitted. The
above links were opened and checked 2026-12-08. Product behaviour, limits and
regions beyond the points stated from that check are **unverified**;
PG-OPEN-002 requests evidence-verifier review, including feature
availability, limitations and lifecycle. No exception is approved.

Add separate flexible-server and cluster/node variants, client and management
flows, DNS, backups and trust boundaries to the diagram placeholder. Pillar
checks: **Reliability** exercise failover and restore for each variant;
**Security** test each network mode, roles and encrypted client paths;
**Cost Optimization** account for standby, replicas, nodes and backup;
**Operational Excellence** plan extension updates, patch windows, rebalancing
and incident escalation; **Performance Efficiency** benchmark skew,
cross-node queries, storage and connections. PG-OPEN-003–005 retain the
unresolved threat, pattern, guardrail lifecycle, deployment, operational
acceptance and diagram gaps; no Azure test or deployment is evidenced. The
PostgreSQL module does not build elastic clusters.
