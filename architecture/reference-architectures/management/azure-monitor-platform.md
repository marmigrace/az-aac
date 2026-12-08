---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Monitor platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Management; identity, networking, security and governance dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | Repository context, 2026-12-08; sources checked by the author on 2026-12-08; no independent design review recorded |

## Business need and platform outcome

The approved 30-topic programme and request (SRC-001) call for a reusable
monitoring platform architecture. The recommended outcome is an agreed platform
interface for collection, access, alerting and operations across consumers,
not a workload observability design. Business sponsor, actual estate,
baseline and measurable outcomes are unverified.

## Applicability and boundaries

Use where teams need a shared monitoring capability and can agree data access,
retention, incident routing and cost allocation. Separate or independently
operated monitoring may suit incompatible isolation, residency or ownership
needs; assess it rather than assuming a single shared workspace. Workloads
own their instrumentation, signal meaning and response; the platform would
own shared service configuration and published interfaces. SIEM, application
design, business alerts and downstream incident tools are external.

Assume consumers can supply an inventory of sources, classification, access
needs, regions, volume and alert owners. Identity, landing zone, network,
governance and incident tooling are provided separately. Platform and
dependency owners must verify these assumptions, service availability,
compatibility and constraints; without them placement and estimates cannot be
agreed. No actual platform baseline or target is evidenced.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload and platform teams submit telemetry, query authorised data and receive alerts; operators manage configuration. Specific ingestion, query, alert and management interfaces, versions and eligibility are TBD. | Platform and consumer owners; agreement missing. |
| Variants and prerequisites | Shared or separated workspaces are candidates; approved regions, sources, identity, network, classification and data ownership are inputs. Support for each source and variant is unverified. | Platform, network, identity and consumer owners; evidence missing. |
| Service expectations | Availability, support hours, response times, ingestion latency, recovery objectives, retention and capacity are TBD; no SLO or support commitment. | Service owner; agreement missing. |
| Ownership | Platform recommends shared configuration and operations; consumers supply signals, access needs and responders; enterprise teams supply dependencies. Provider support and escalation boundaries are TBD. | All roles recommended, not assigned. |

## Requirements and traceability

SRC-001 supplies the requested architecture scope, not an approved enterprise
service requirement. The requirements below are design needs derived from it;
their criteria and authority require owner agreement. SRC-002 is repository
guidance, not proof of enforcement.

| Source ID | Source | Verification |
| --- | --- | --- |
| SRC-001 | [Programme](../../../TODO.md) and public-safe task request | Programme agreed 2026-12-08; request is not a versioned requirements record. |
| SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository source; applicability to paths and resources must be checked. |
| SRC-003 | [Azure Monitor overview](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/overview) | Checked by the author on 2026-12-08; no independent design review recorded. Covers collection, logs, metrics and distinct workspace types. |
| SRC-004 | [Management domain register](../../capabilities/azure-domain-register.yaml) and [patterns](../../patterns/management/README.md) | Register v1; planned monitor path; [planned pattern](../../patterns/management/central-monitoring.md) exists with no Terraform, controls or tests. |
| SRC-005 | [HTTP Data Collector API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-collector-api) | Checked 2026-12-08. Covers end of support and lack of Private Link Scope support. |

| Requirement ID | Need and source | Acceptance criterion | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| MON-REQ-001 | Offer defined collection, query and alert interfaces and ownership (SRC-001, SRC-003) | Interface versions, onboarding and access criteria TBD | Contract, MON-DEC-001; [planned pattern](../../patterns/management/central-monitoring.md): no Terraform, controls or tests | Consumer integration and access tests missing; platform owner. |
| MON-REQ-002 | Protect telemetry and management paths (SRC-001, SRC-002) | Classification, access, network and encryption criteria TBD; GR-001/002 apply by scope | MON-DEC-002; [planned pattern](../../patterns/management/central-monitoring.md): no Terraform, controls or tests | Test permitted and denied access, paths and encryption; security and network owners, evidence missing. |
| MON-REQ-003 | Make monitoring recoverable and operational (SRC-001) | Availability, RTO, RPO, retention and escalation TBD | MON-DEC-003; [planned pattern](../../patterns/management/central-monitoring.md): no Terraform, controls or tests | Exercise failure, recovery and alert routing; operations owner, evidence missing. |
| MON-REQ-004 | Manage capacity, performance and cost (SRC-001, SRC-002) | Volume, latency, throughput, budget and GR-003 values TBD | MON-DEC-004; [planned pattern](../../patterns/management/central-monitoring.md): no Terraform, controls or tests | Load and cost reconciliation missing; platform and finance owners. |
| MON-REQ-005 | Trace changes, controls and evidence (SRC-001, SRC-002) | Approved gates and version-specific evidence TBD | MON-DEC-005; deployment and guardrails | Engineering, security and operations reviews missing. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and MON-DEC-001–005 | This design v0.1; request and repository sources above; enterprise source of truth unverified | MON-REQ-001–005; platform owner to agree criteria and decision authority. |
| Pattern and component | SRC-004 register v1; [planned pattern](../../patterns/management/central-monitoring.md) exists with no Terraform, controls or tests; module does not exist | MON-REQ-001–005; engineering to define scope and revision. |
| Guardrails and controls | SRC-002 files, working-tree revision unverified; [control inventory](../../../infra/policy-as-code/README.md) | MON-REQ-002, 004–005; policy owner to establish applicable coverage. |
| Deployment, tests and evidence | No Monitor root, test revision or results identified; [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold | MON-REQ-001–005; engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed canonical
cross-artefact record was identified. Repository owner to confirm provenance,
revision and source of truth; links and IDs do not prove implementation.

## Platform architecture

### Topology and flows

**Diagram placeholder:** create a logical context view and, when
placement is agreed, a separate deployment view. Show recommended platform and
external boundaries, regions, identities, collection, query, alert and control
flows, network dependencies and trust transitions. Editable source and render
are pending; no diagram or deployment is evidenced.

Recommended logical flow, not an implementation:

1. External platform and workload sources send permitted telemetry across
   approved connectivity into platform-managed collection and storage.
2. Authorised consumers cross an identity and data-access boundary to query
   their permitted data; classification and access isolation need validation.
3. Platform alert configuration evaluates selected signals and sends
   notifications to external incident responders. Consumer teams own the
   meaning and response to their alerts; routing and delivery need testing.
4. Operators use a management interface to configure the service; identity,
   governance, network and cost services are external dependencies.

The Microsoft overview (SRC-003) describes Azure Monitor collection, logs and
metrics, and distinct workspace types; they are not interchangeable by
assumption. The author checked it on 2026-12-08; no independent design review
is recorded. The appropriate resources, data paths, supported
endpoints, regional placement, retention and versions are not yet selected
or verified. No particular private access, failover or recovery behaviour is
assumed.

**Do not build on the legacy HTTP Data Collector API.** Support for it ended on
14 September 2026, although ingestion continues to function, and it does not
support Azure Monitor Private Link Scope (SRC-005). **Recommended:** require the
Logs ingestion API for custom senders, and inventory legacy senders and plan
their migration (MON-REQ-002, MON-REQ-003).

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Collection and telemetry sources | Ingest selected signals, MON-REQ-001–004 | Source configuration and ingestion interface; compatibility and schemas TBD | Platform and consumer; SRC-003, configuration unverified. |
| Logs and metrics, workspace types | Store or access relevant signals, MON-REQ-001–004 | Resource type, query, access and region need selection; distinguish workspace types | Platform; SRC-003, service-specific details unverified. |
| Alerts and incident routing | Detect and route, MON-REQ-001, 003–004 | Rules, recipients and external incident integration TBD | Platform and consumer responders; no delivery evidence. |
| Identity, connectivity and governance | Trust, controls and attribution, MON-REQ-002, 004–005 | Enterprise identity, network, tagging and change interfaces; GR-001–003 | Dependency owners; configuration and tests missing. |

Standards: GR-001/002/003 are repository requirements when in scope;
selection of resource topology, least-privilege access and actionable alerts
are community recommendations, not Microsoft mandates. API versions,
interoperability, supported network controls and limits are unverified.

### Enterprise integration

| Area | Interface and responsibility boundary | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner supplies placement and governance scopes; platform owner selects resources; consumer supplies service context. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold only. |
| Identity | Identity owner supplies identities and access process; platform owner scopes access; consumers request and review access. | Roles, lifecycle and denied-access tests TBD. |
| Networking | Network owner supplies approved paths and DNS; platform and consumers validate endpoint support and reachability. | GR-001 applies to relevant networks; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended, not accepted. |
| Governance | Governance owner agrees scopes, tag values, policy and exceptions; platform maintains configuration. | Assignments, exception approval and coverage unverified. |
| Monitoring | Platform owner monitors collection and alert delivery; consumer owns workload signals and response; incident service owner owns external routing. | Recipients, support and retention agreement missing. |

## Application Insights

[Application Insights](https://learn.microsoft.com/azure/azure-monitor/app/app-insights-overview)
is the application performance monitoring feature of Azure Monitor. Microsoft
states:

- Supported server-side scenarios use OpenTelemetry. Browser apps use the
  Application Insights JavaScript SDK, which does not use OpenTelemetry.
- Applications are configured with the resource's connection string. Some
  platforms offer automatic instrumentation.
- Experiences include application map, live metrics, failure and performance
  views, availability tests and alerts.
- Firewalls must allow telemetry to reach the ingestion endpoints.

Recommended: consumers own instrumentation, sampling and what their signals
mean; the platform owner agrees resource and workspace layout, access,
retention and cost allocation (MON-REQ-001 to 004). Keep secrets and
unnecessary personal data out of telemetry. Language, hosting and preview
support must be checked for each workload; none is verified here.

## Technical design and decisions

All decisions are recommendations with no accountable decision-maker or acceptance
evidence. The [ADR catalogue](../../adrs/README.md) has relevant
observability, reliability and cost candidates, not an accepted Monitor ADR.
Ask the repository owner whether consequential choices need new ADRs.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| MON-DEC-001 | MON-REQ-001, 004 | Define a shared service contract, then select workspace types and isolation per data and operating boundary. Centralisation simplifies operations but concentrates access and cost. | Recommended; platform owner TBD. |
| MON-DEC-002 | MON-REQ-002, 005 | Apply least privilege, approved encrypted paths and supported private paths per GR-001/002; document exceptions. Private connectivity adds DNS and operational dependencies. | Recommended; security and network owners TBD; support unverified. |
| MON-DEC-003 | MON-REQ-003 | Agree retention, recovery and alert ownership before onboarding; retain configuration and test recovery through an authorised process. Longer retention and resilience increase cost. | Recommended; operations owner TBD. |
| MON-DEC-004 | MON-REQ-004 | Forecast volume, queries and alert demand, allocate shared charges and review capacity. Detailed allocation adds overhead. | Recommended; platform and finance owners TBD. |
| MON-DEC-005 | MON-REQ-005 | Version interfaces and changes; gate deployment on controls, tests and operational handover. This adds lead time. | Recommended; engineering and operations owners TBD. |

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared collection and storage | MON-REQ-001–004, MON-DEC-001 | Easier common operations; evaluate blast radius, access separation and shared-cost allocation. |
| Separate resources by boundary | MON-REQ-001–004, MON-DEC-001 | Fits distinct residency, ownership or isolation needs; higher administrative and cost overhead. |
| External monitoring platform | MON-REQ-001, 003, MON-DEC-001 | Consider if service contract cannot be met; integration, security and ownership require separate assessment. |

No exception is approved. Record scope, reason, residual risk, compensating
controls, accountable approver, review or expiry and evidence before reliance.

## Security and threat model

Assets include telemetry, alert configuration, access grants and deployment
state. The flows above cross source, network, identity, data and responder
boundaries. This preliminary table is not a security review; security owner
must produce a threat model and risk acceptance. All owners are unassigned.

| Risk ID and controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- |
| MON-RISK-001: data exposure, MON-REQ-002, GR-001/002 | Classify and minimise data; scope access and network paths; security and platform owners. | Denied access, DNS, transport and encryption tests missing. Sensitive data or misconfiguration may still expose records; acceptance unverified. |
| MON-RISK-002: forged, lost or excessive telemetry, MON-REQ-001–004 | Authenticate supported sources, monitor collection health and capacity; platform and consumer owners. | Source coverage and loss tests missing; blind spots remain; acceptance unverified. |
| MON-RISK-003: alert or configuration tampering, MON-REQ-003/005 | Separate change and responder duties; review configuration and delivery; operations owner. | Change audit and end-to-end alert tests missing; undetected incidents remain; acceptance unverified. |
| MON-RISK-004: cost or retention drift, MON-REQ-003/004, GR-003 | Review retention, usage and effective tags; platform and finance owners. | Reconciliation missing; unallocated spend or premature data loss remains; acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| MON-REQ-001–005 | [Central monitoring](../../patterns/management/central-monitoring.md), planned: no Terraform, controls or tests | Collection, storage, alerting and operating contract need patterns, constraints, tests and owners. |
| MON-REQ-002 | [Network guidance](../../reference-architectures/networking/hub-spoke-landing-zone.md), design; ADR-0001 Recommended | Dependency only, not a selected or verified Monitor endpoint pattern; service support and DNS need validation. |

## Well-Architected Framework and evidence

Platform-level assessment, not certification. SRC-003 provides product
context; the author checked it on 2026-12-08, with no independent design review
recorded. It is not evidence for the choices below. The other
Microsoft Learn links were opened and checked 2026-12-08. Request an
evidence-verifier review of service behaviour, limits and regional support
before reliance.

| Pillar | IDs and design response | Trade-off and evidence gap | Guidance |
| --- | --- | --- | --- |
| Reliability | MON-REQ-003, MON-DEC-003: test collection, alerting and configuration recovery | RTO/RPO, retention and failure behaviour unverified | SRC-003 (context only) |
| Security | MON-REQ-002, MON-DEC-002: scoped access and protected paths | Private connectivity and encryption options unverified | SRC-002, SRC-003 (context only) |
| Cost Optimization | MON-REQ-004, MON-DEC-004: forecast and allocate usage | Rates, retention and budgets unverified | SRC-003 (context only) |
| Operational Excellence | MON-REQ-001/003/005, MON-DEC-003/005: define routing and change ownership | No runbook, support agreement or test | SRC-003 (context only) |
| Performance Efficiency | MON-REQ-001/004, MON-DEC-001/004: assess throughput and query needs | Latency, limits and representative load evidence missing | SRC-003 (context only) |

## Operating model and consumer lifecycle

Roles and activities are recommended, not accepted.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree supported interfaces, access, routing and cost allocation. | Supply sources, classification, volumes, retention needs and responder; validate integration. | Contract, acceptance and runbook missing. |
| Operations | Monitor collection, service health, alert delivery, capacity, cost and configuration; coordinate incidents and recovery. | Own workload signals and response; identity, network and incident owners maintain dependencies. | Support hours, escalation and exercises TBD. |
| Change and transition | Assess affected consumers, APIs, retention and controls; version, communicate, test migration and establish rollback triggers. | Test compatibility and migration; dependency owners approve changes. | Baseline, plan and approval missing; deleted telemetry may not be recoverable, verify before change. |
| Exceptions and deprecation | Record risk, approval and expiry; agree notice and support period before retirement. | Accept risk through authorised role and migrate integrations. | No exception, schedule or approval evidenced. |
| Offboarding | Remove access and routing; execute authorised retention or disposal and retire resources. | Confirm legal hold, data handover and deletion authority. | Evidence and runbook missing. |

Recovery and retention assumptions: no numeric objective or retention period
is assumed. Owners must agree whether data, rules, configuration and
dependencies can be recovered, in what order and from what source, and test
restoration and alert delivery. Do not equate configuration recreation with
telemetry recovery. Estimate cost from ingestion volume, retention, queries,
alerts, network and shared operations as applicable; pricing, quantities,
allocation and budget are unverified and require a current estimate.

## Deployment and guardrails

No Monitor module, runnable root or Terragrunt entrypoint is identified.
The [register](../../capabilities/azure-domain-register.yaml) lists a planned
`management/monitor/` path, not an existing component. The
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding only. Engineering must agree versions, region, inputs,
identity, backend/state ownership, access, recovery and transition; modules
must remain flat and independent, with cross-domain composition only in the
reference landing zone. Terragrunt must not bypass that boundary.

| Requirements | Pattern and component | Root, inputs and evidence |
| --- | --- | --- |
| MON-REQ-001–005 | [Planned pattern](../../patterns/management/central-monitoring.md): no Terraform, controls or tests. No component | Root and versions missing; source inventory, region, access, retention, routing and cost inputs TBD. No test result or deployment; engineering owner. |

The [control inventory](../../../infra/policy-as-code/README.md) describes
ACR-scoped partial controls and VNet tag controls, not Monitor coverage.
No relevant Monitor-specific lifecycle controls were identified. File
existence does not demonstrate equivalent coverage or live enforcement.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| MON-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md): controlled network paths | Monitor-specific check missing | Policy and tests missing | Definition and assignment for this design unverified | Flow, private support and DNS tests missing; network and policy owners. |
| MON-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption and transport | Monitor-specific check missing | Policy and tests missing | Definition and assignment for this design unverified | Service encryption, endpoint and key evidence missing; security and policy owners. |
| MON-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): taggable resources | Monitor-specific check missing | Policy and tests missing | Definition and assignment for this design unverified | Tag support, values and attribution unverified; finance and policy owners. |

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

Architecture approval is not deployability; deployability is not a live
deployment or control assignment. Environment-specific verification and
authorisation are separate, not prerequisites for general architecture
approval. No gate or reviewer acceptance has been agreed.

## Validation checklist

- [ ] Agree sourced requirements, criteria, provenance and traceability.
- [ ] Confirm contract, integrations, ownership and service expectations.
- [ ] Inventory senders that use the legacy HTTP Data Collector API.
- [ ] Review threat model, controls, tests and residual risk.
- [ ] Verify all five WAF assessments and product behaviour.
- [ ] Verify pattern, deployment root, lifecycle controls and evidence.
- [ ] Exercise onboarding, recovery, change and offboarding.
- [ ] Agree gates and collect separate dated reviewer acceptances.

## Open items

| ID | Related IDs | Gap and impact | Owner and action | Status |
| --- | --- | --- | --- | --- |
| MON-OPEN-001 | MON-REQ-001/003 | Contract, owners, objectives and retention missing; adoption cannot be assessed. | Platform and consumer owners: agree criteria and service expectations; date TBD. | Open |
| MON-OPEN-002 | MON-DEC-001/002 | Workspace, region, data boundaries, endpoint support and limits unverified. | Architecture and evidence-verifier: check current Microsoft sources and document choices; date TBD. | Open |
| MON-OPEN-003 | MON-REQ-002/005 | Threat model, lifecycle controls and risk acceptance missing. | Security and policy owners: assess and test; date TBD. | Open |
| MON-OPEN-004 | MON-REQ-001–005 | [Planned pattern](../../patterns/management/central-monitoring.md) has no Terraform, controls or tests; root, state, runbooks and evidence absent. | Repository owner coordinate engineering and operations; date TBD. | Open |
| MON-OPEN-005 | MON-REQ-004 | Usage, pricing, budget and attribution unknown. | Platform and finance owners: estimate and reconcile; date TBD. | Open |
| MON-OPEN-006 | MON-REQ-005 | Diagram, shared traceability model, gate decisions and reviewer acceptance absent. | Repository owner: agree model and arrange views; reviewers record evidence; date TBD. | Open |

## Related artefacts and sources

- [Management pattern index](../../patterns/management/README.md);
  Monitor service guide, selection guide and workload composition not identified.
- [ADR catalogue](../../adrs/README.md); no Monitor-specific accepted ADR.
- [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars):
  opened and checked 2026-12-08.
- [Azure Monitor overview](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/overview):
  checked by the author on 2026-12-08; no independent design review recorded.
  The check covers the limited claims in SRC-003.
- [SRC-005] — [HTTP Data Collector API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-collector-api):
  checked 2026-12-08.
