---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Site Recovery platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Management; compute, networking, identity, security and governance dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | Repository context, 2026-12-08; overview source checked during authoring on 2026-12-08, not independently verified |

## Business need and platform outcome

The agreed 30-topic programme and task request (ASR-SRC-001) call for a
reusable platform recovery service interface. The recommended outcome is a
governed way to request, configure, observe and exercise replication and
failover, with clear consumer responsibilities. Azure Site Recovery provides
replication and failover capabilities and requires dependency and recovery
planning (ASR-SRC-003). Actual business outcomes, estate, baseline, target
state and sponsor are unverified.

## Applicability and boundaries

Consider this platform interface when a consumer can identify its assets,
dependencies, recovery authority and objectives, and the intended source,
destination and configurations are verified as supported. This is not a
complete workload disaster recovery solution: application consistency,
orchestration across dependencies, business continuity, data validation,
recovery order and acceptance belong to the consumer.

Replication and failover are not backup or long-term retention. The separate
[Azure Backup platform design](azure-backup-platform.md) covers protection and
restore interfaces; consumers must assess both capabilities against their
risks, including corruption or destructive changes. Neither proves
coverage or substitutes for a tested workload recovery plan.

Assume enterprise landing zone, identity, network, monitoring, incident and
cost services are supplied separately. Consumers supply inventory, owners,
classification, dependencies, change rates, recovery needs and authorisations.
Platform and dependency owners must verify these assumptions, the source and
destination environments, service limits, availability and recovery paths
before onboarding. No region, licensing entitlement, deployed resources or
existing protection is assumed.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload and platform teams request onboarding, review health, request an exercise or authorised failover and coordinate return. Operators administer protection and recovery configuration. Request channels, Azure management interfaces, API versions and eligible assets TBD. | Platform and consumer owners; agreement missing. |
| Variants and prerequisites | Azure Site Recovery supports Azure-to-Azure and external-to-Azure replication in general (ASR-SRC-003). This platform does not yet offer either; both are candidate source/destination variants. Verify exact source types, versions, regions, dependencies and restrictions before selecting either. Consumer supplies inventory, authority and recovery requirements; enterprise owners supply destination capacity and connectivity. | Platform, consumer and dependency owners; support unverified. |
| Service expectations | Protection coverage, replication health, support hours, response, RPO, RTO, exercise frequency and recovery capacity are TBD. No service or workload SLO is agreed. | Service and workload owners; agreement missing. |
| Ownership | Platform recommends shared configuration, monitoring and coordination; consumers own assets, workload sequence, data and acceptance. Identity, network, destination, provider and incident escalation boundaries require agreement. | Roles recommended, not assigned. |

## Requirements and traceability

The programme specifies a topic, not approved enterprise service
requirements. The needs below are derived from the request and repository
guardrails; acceptance criteria and accountable authority remain unverified.

| Source ID | Source | Verification |
| --- | --- | --- |
| ASR-SRC-001 | [Programme](../../../TODO.md), agreed for delivery 2026-12-08, and task request | Request is not a versioned requirements record; no workload requirements or approval implied. |
| ASR-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guidance; applicability depends on paths and resource scope, not evidence of enforcement. |
| ASR-SRC-003 | [Azure Site Recovery overview](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-overview) | Opened and checked 2026-12-08 for replication, failover, failback, dependencies, recovery planning and general Azure-to-Azure and external-to-Azure support. |
| ASR-SRC-004 | [Domain register](../../capabilities/azure-domain-register.yaml) and [management patterns](../../patterns/management/README.md) | Register v1; planned Monitor path, no Site Recovery pattern or component listed. |

| Requirement ID | Platform need and source | Acceptance criteria | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| ASR-REQ-001 | Define consumers, eligible variants, interfaces and dependencies (ASR-SRC-001/003/004). | Support matrix, interface versions and onboarding criteria TBD. | Contract, ASR-DEC-001; no pattern. | Compatibility and onboarding review missing; platform and consumer owners. |
| ASR-REQ-002 | Coordinate replication, recovery planning and authorised failover with consumers (ASR-SRC-001/003). | Scope, RPO, RTO, recovery point, exercise and acceptance criteria TBD. | Flows, ASR-DEC-002; no pattern. | Replication health, isolated exercise, failover and return evidence missing; recovery and consumer owners. |
| ASR-REQ-003 | Protect management, replicated data and recovery paths (ASR-SRC-001/002). | Access, encryption and network criteria TBD; GR-001/002 apply by scope. | ASR-DEC-003; no pattern. | Access, path and encryption tests missing; security and network owners. |
| ASR-REQ-004 | Plan capacity, performance and cost (ASR-SRC-001/002). | Change rate, capacity, budget, attribution and GR-003 values TBD. | ASR-DEC-004; no pattern. | Capacity, throughput and cost review missing; platform and finance owners. |
| ASR-REQ-005 | Monitor, operate and govern the service lifecycle (ASR-SRC-001/002). | Ownership, alerting, gates, control and evidence criteria TBD. | ASR-DEC-005; no pattern. | Alert, lifecycle control and review evidence missing; operations and engineering owners. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and ASR-DEC-001–005 | This design v0.1; ASR-SRC-001–004; enterprise source of truth unverified. | ASR-REQ-001–005; platform owner to agree criteria and decision authority. |
| Pattern and component | ASR-SRC-004 register v1; no Site Recovery pattern or golden component identified. | ASR-REQ-001–005; engineering to identify or recommend implementation. |
| Guardrails and controls | ASR-SRC-002, working-tree revision unverified; [control inventory](../../../infra/policy-as-code/README.md). | ASR-REQ-003–005; policy owner to verify scope and lifecycle coverage. |
| Deployment, tests and evidence | No Site Recovery root, tested revision or results identified; [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold only. | ASR-REQ-001–005; engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed canonical
cross-artefact record was identified. Repository owner to confirm provenance,
revision and source of truth; links and IDs do not prove implementation.

## Platform architecture

### Topology and flows

**Diagram placeholder:** create a logical context view and, once
placement is agreed, a separate deployment view. Show recommended versus
implemented elements; source and recovery environments and regions; service
management and protection boundaries; consumer and operator identities;
replication, exercise, failover, return, management and alert flows; and
external dependencies and trust transitions. Editable source and render are
pending; no diagram or deployment is evidenced.

Recommended logical flow, not an implementation:

1. A consumer requests protection and supplies the source inventory,
   dependency map, recovery authority and objectives. Platform and dependency
   owners verify compatibility, destination readiness and prerequisites.
2. The platform configures the selected service protection boundary and
   monitors replication from source to the recovery environment. Data and
   control paths cross source, service and destination trust boundaries;
   exact paths and controls depend on the verified variant.
3. An authorised operator coordinates an isolated recovery exercise or
   failover using an agreed recovery point and destination. The consumer
   validates workload dependencies, data, sequencing and business acceptance.
   Isolation and supported service operations must be verified for the variant.
4. Owners agree when and how to return, re-establish protection and reconcile
   changes after recovery. You can fail back to the primary location once it is
   running again (ASR-SRC-003). Failback prerequisites, reprotection and
   reversal behaviour for each variant are unverified; do not assume them, or
   that a recovery point is suitable, without validation.
5. Operators route health and incident signals to the external monitoring
   and response services; identity, network, governance and destination
   capacity remain separately owned dependencies.

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Consumer request and inventory | Eligibility, authority and recovery inputs, ASR-REQ-001/002/005 | Intake and asset inventory; interface and versions TBD. | Platform and consumer; contract unagreed. |
| Site Recovery service and protection configuration | Replication and failover coordination, ASR-REQ-001–005 | Azure management interface and protection boundary; resource type, placement and configuration TBD. | Platform; overview ASR-SRC-003, detailed support unverified. |
| Source and recovery environments | Replicated assets, destination capacity and recovery paths, ASR-REQ-001–004 | Compute, storage, network, identity and dependency readiness; compatibility TBD. | Consumer and dependency owners; no environment evidenced. |
| Recovery coordination | Authorised exercise, failover, return and validation, ASR-REQ-002/005 | Recovery plan and runbooks; workload ordering and acceptance external. | Recovery and consumer owners; runbooks missing. |
| Identity, network, telemetry and governance | Controlled access, connectivity, alerts and attribution, ASR-REQ-003–005 | Enterprise services and GR-001–003; integration and support TBD. | Dependency owners; configuration and tests missing. |

Service APIs, agents, encryption options, networking, interoperability and
limits are not verified. Privilege separation, exercises and monitored
coverage are recommended design practices, not Microsoft mandates.

### Enterprise integration

| Area | Interface and responsibility boundary | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner provides source and destination placement, quotas and governance; platform verifies service prerequisites; consumer identifies dependencies. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold only; placements and quotas TBD. |
| Identity | Identity owner provides lifecycle and emergency access; platform scopes administration and recovery; consumer authorises workload actions. | Roles, privileges, separation and denied-access tests TBD. |
| Networking | Network owner supplies approved source, service, exercise and destination paths and DNS; platform and consumer validate flows. | GR-001 applies by scope; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended. Private connectivity support and DNS unverified. |
| Governance | Governance owner agrees scopes, tags, policies and exception process; platform maintains configuration. | Assignments, exemptions and resource applicability unverified. |
| Monitoring | Platform monitors protection and recovery operations; consumer validates workload health; incident owner provides routing. | [Monitor design](azure-monitor-platform.md); signals, recipients, retention and support hours TBD. |

## Technical design and decisions

All decisions below are recommended, with accountable decision-makers and
acceptance evidence unassigned. The [ADR catalogue](../../adrs/README.md)
contains reliability, identity, data protection and cost candidates, not an
accepted Site Recovery decision. Ask the repository owner whether consequential
choices need ADRs.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| ASR-DEC-001 | ASR-REQ-001/003 | Offer only individually verified variants; group protection boundaries by ownership, isolation and supported placement. Shared boundaries may simplify operations but concentrate access and impact. | Recommended; platform owner TBD. |
| ASR-DEC-002 | ASR-REQ-002/005 | Agree recovery authority, dependencies, recovery points, exercises, failover and return procedures per consumer. More thorough exercises require capacity and coordination. | Recommended; recovery and consumer owners TBD; ASR-SRC-003. |
| ASR-DEC-003 | ASR-REQ-003 | Separate privileged configuration and recovery authority where feasible; apply GR-001/002 to relevant paths and test access and encryption. Controls depend on service support. | Recommended; security owner TBD. |
| ASR-DEC-004 | ASR-REQ-004 | Forecast source change rate, destination capacity, transfer and operational costs; attribute shared costs. Estimates depend on variant, pricing and usage. | Recommended; platform and finance owners TBD. |
| ASR-DEC-005 | ASR-REQ-001/005 | Reconcile inventory and replication health, route incidents and version changes with recovery and rollback plans. This adds operating effort. | Recommended; operations owner TBD. |

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Azure-to-Azure candidate | ASR-REQ-001/002/004, ASR-DEC-001/002 | Assess when both environments are Azure; support, region pair, asset restrictions and destination readiness must be verified. |
| External-to-Azure candidate | ASR-REQ-001–004, ASR-DEC-001/002 | Assess when the source is outside Azure; source platform, connectivity, prerequisites and return procedures must be verified. May add source-side operational dependencies. |
| Alternative replication or workload-native recovery | ASR-REQ-001/002, ASR-DEC-001/002 | Assess where compatibility, consistency or recovery needs differ; separately design and verify its contract and operations. |
| Backup and restore | ASR-REQ-002, ASR-DEC-002 | Complementary protection and restore interface, not equivalent to replication or failover; retention and workload recovery choices remain consumer decisions. |

No exception is approved. Record scope, rationale, compensating controls,
residual risk, accountable approver, review or expiry date and acceptance
evidence before reliance.

## Security and threat model

Assets include replicated data, recovery points, configuration, identities,
management state and destination resources. Source-to-service, operator-to-
management and service-to-destination flows cross trust boundaries. This
preliminary assessment is not a security review; a security owner must
produce a threat model and obtain risk acceptance. All roles are unassigned.

| Risk ID and requirements/controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- |
| ASR-RISK-001: unauthorised failover, configuration change or data access; ASR-REQ-003/005, GR-001/002 | Scope privileges, separate authorisation and monitor changes; security and platform owners. | Denied access and audit tests missing; privileged compromise remains; acceptance unverified. |
| ASR-RISK-002: exposed replication or recovery data; ASR-REQ-003, GR-001/002 | Document flows, validate network boundaries, encryption and key dependencies; network and security owners. | Transport, at-rest, DNS and key recovery evidence missing; disclosure risk remains; acceptance unverified. |
| ASR-RISK-003: tampering, corruption or unusable recovery point; ASR-REQ-002/003/005 | Monitor health, restrict changes and exercise recovery with consumers; assess independent backup. | Consistency, recovery point and exercise evidence missing; replication may carry corruption; acceptance unverified. |
| ASR-RISK-004: failed or conflicting recovery, capacity or dependency outage; ASR-REQ-001/002/004/005 | Map dependencies, verify destination capacity, authorisation and return plan; recovery and consumer owners. | End-to-end sequence and capacity tests missing; residual business impact and acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| ASR-REQ-001–005 | [Management patterns](../../patterns/management/README.md): none documented or deployable. | No Site Recovery golden component, supported variants or constraints; engineering owner to recommend and validate. |
| ASR-REQ-003 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), Recommended; not a service pattern. | Network dependency only; no verified Site Recovery endpoint, DNS or path design. |

## Well-Architected Framework and evidence

Platform-level assessment, not certification. ASR-SRC-003 supports only the
overview claims stated above; the responses below are recommendations. The
[WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
link was opened and checked 2026-12-08. Request an
evidence-verifier review of all service-specific behaviour, limits, regional
support and current sources before reliance; no such review is evidenced.

| Pillar | IDs and design response | Trade-off and evidence gap | Guidance |
| --- | --- | --- | --- |
| Reliability | ASR-REQ-001/002, ASR-DEC-001/002: map dependencies and exercise recovery. | Recovery objectives, consistency, return and destination availability unverified. | ASR-SRC-003. |
| Security | ASR-REQ-003, ASR-DEC-003: control recovery authority, data and paths. | Service controls and threat assessment unverified. | ASR-SRC-002. |
| Cost Optimization | ASR-REQ-004, ASR-DEC-004: forecast and allocate protection and recovery costs. | Pricing, licence, quantities, budget and attribution unverified. | ASR-SRC-002. |
| Operational Excellence | ASR-REQ-005, ASR-DEC-005: reconcile health and route incidents. | Runbooks, support agreement, alert and change tests missing. | ASR-SRC-003. |
| Performance Efficiency | ASR-REQ-002/004, ASR-DEC-002/004: assess change rate and destination capacity against agreed recovery needs. | Throughput, scale, concurrency and representative measurements missing. | ASR-SRC-003. |

## Operating model and consumer lifecycle

Responsibilities are recommended, not accepted; provider support and escalation
boundaries remain unagreed.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Verify variant support and prerequisites; agree access, protection scope, alerts and allocation. | Supply inventory, owners, objectives, dependencies, recovery authority and destination needs; dependency owners confirm capacity and connectivity. | Contract, support check and onboarding acceptance missing. |
| Operations | Monitor coverage and health, failures, capacity, cost and changes; coordinate incidents and exercises. | Own workload runbook, dependency order, data validation and business acceptance; incident owner supplies escalation. | Support hours, alert tests and exercise cadence TBD. |
| Change and transition | Assess compatibility and impact on protection, interfaces and controls; version and communicate changes; agree migration, rollback triggers and recovery procedures. | Test workload recovery and approve changes; dependency owners validate source and destination. | Plan and approvals missing. Reversal and recovery-point availability are not assumed; verify before change. |
| Exceptions and deprecation | Record risk, approval and expiry; agree notice, support period and replacement before retirement. | Authorised owner accepts risk and validates alternative recovery. | No exception, schedule or approval evidenced. |
| Offboarding | Remove protection, access and resources only after authorised handover and disposition decisions. | Confirm replacement coverage, recovery point and data obligations, and deletion authority. | Runbook and disposition evidence missing. |

Recovery of the platform configuration, identities, operational records and
dependencies must be planned separately from workload recovery. Owners must
agree failover authority, recovery point selection, exercise isolation,
return, reprotection, failure escalation and evidence. No numeric objectives,
exercise schedule or retention period are assumed.

## Deployment and guardrails

No Site Recovery module, runnable root or Terragrunt entrypoint was identified.
The [register](../../capabilities/azure-domain-register.yaml) lists a planned
Monitor path, not a Site Recovery component. The
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding only. Engineering must agree versions, inputs, source and
destination, access, state/backend ownership and recovery, and transition.
Modules must remain flat and independent; cross-domain composition belongs
only in the reference landing zone. Terragrunt must not bypass that boundary.

| Requirements | Pattern and component | Root, inputs and evidence |
| --- | --- | --- |
| ASR-REQ-001–005 | No management pattern or Site Recovery component. | Root, backend and versions missing; inventory, variant, placement, identity, network, recovery and cost inputs TBD. No test result or deployment; engineering owner. |

The [control inventory](../../../infra/policy-as-code/README.md) describes
partial ACR controls, not Site Recovery coverage; VNet tag controls are also
resource-specific. File existence does not establish equivalent coverage or
live enforcement.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| ASR-REQ-003, [GR-001](../../guardrails/GR-001-network-isolation.md): controlled paths | Site Recovery-specific check missing. | Policy and tests missing. | Definition and assignment for this design unverified. | Variant flows, endpoint support and DNS tests missing; network and policy owners. |
| ASR-REQ-003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption and transport | Site Recovery-specific check missing. | Policy and tests missing. | Definition and assignment for this design unverified. | Encryption, endpoint and key evidence missing; security and policy owners. |
| ASR-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): taggable resources | Site Recovery-specific check missing. | Policy and tests missing. | Definition and assignment for this design unverified. | Tag support, values and attribution unverified; finance and policy owners. |

No local control test command, result, revision or live assignment evidence is
available for this design. Coordinate control implementation with the
repository owner and engineering; do not infer enforcement.

## Promotion gates and acceptance

Example gates only, subject to owner agreement:

| Gate | Evidence to obtain | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, sources, traceability, contract and open risks reviewed. | Platform architecture owner; no acceptance recorded. |
| Architecture approval | Trade-offs, threat model, exceptions and ownership accepted separately. | Architecture, security, engineering and operations reviewers; all unverified. |
| Deployable | Versioned pattern, root, inputs, tests, guardrails and operational arrangements reviewed. | Engineering, security and operations reviewers; all unverified. |

Architecture approval is not deployability; deployability is not live
deployment, control assignment or operational acceptance. Environment-specific
verification and authorisation are separate, not prerequisites for general
architecture approval. No gate or reviewer acceptance has been agreed.

## Validation checklist

- [ ] Agree sourced requirements, criteria, provenance and traceability.
- [ ] Confirm contract, supported variants, dependencies and ownership.
- [ ] Review threat model, control tests and residual risk.
- [ ] Verify all five WAF assessments and product behaviour against current sources.
- [ ] Verify pattern, deployment root, lifecycle controls and evidence.
- [ ] Exercise onboarding, recovery, return, change and offboarding.
- [ ] Agree gates and collect separate dated reviewer acceptances.

## Open items

| ID | Related IDs | Gap and impact | Owner and action | Status |
| --- | --- | --- | --- | --- |
| ASR-OPEN-001 | ASR-REQ-001/002 | Inventory, contract, owners, recovery authority, RPO/RTO and acceptance missing; protection cannot be assessed. | Platform and consumer owners: agree scope and criteria; date TBD. | Open |
| ASR-OPEN-002 | ASR-DEC-001/002/003 | Service variants, support matrix, regions, limits, paths, encryption and failback prerequisites unverified; no variant can be offered yet. | Architecture owner to request evidence-verifier review of current Microsoft sources and document choices; date TBD. | Open |
| ASR-OPEN-003 | ASR-REQ-003/005 | Threat model, lifecycle controls and risk acceptance missing. | Security and policy owners: assess and test; date TBD. | Open |
| ASR-OPEN-004 | ASR-REQ-001–005 | Pattern, root, state, tests, runbooks and operational evidence absent. | Repository owner to coordinate engineering and operations; date TBD. | Open |
| ASR-OPEN-005 | ASR-REQ-004 | Change rate, destination capacity, pricing, licence, budget and attribution unknown. | Platform and finance owners: verify assumptions and estimate; date TBD. | Open |
| ASR-OPEN-006 | ASR-REQ-005 | Diagram, shared traceability model, gate decisions and reviewer acceptance absent. | Repository owner: agree model and arrange views; reviewers record evidence; date TBD. | Open |

## Related artefacts and sources

- [Azure Backup platform](azure-backup-platform.md) and
  [Azure Monitor platform](azure-monitor-platform.md): separate designs.
- [Management pattern index](../../patterns/management/README.md) and
  [ADR catalogue](../../adrs/README.md); Site Recovery service guide,
  selection guide and workload composition not identified.
- [Microsoft Site Recovery overview](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-overview):
  checked during authoring on 2026-12-08 for the limited claims in
  ASR-SRC-003, not independently verified.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars):
  opened and checked 2026-12-08.
