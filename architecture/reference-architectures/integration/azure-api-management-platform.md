---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure API Management platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration; AI, security, networking, governance and management dependencies |
| Owner | API platform service owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; repository context and source status below |

## Business need and platform outcome

The [programme](../../../TODO.md) includes an API Management platform (APM-S01).
Recommend a reusable, governed API access and management capability for platform
and application teams, with explicit consumer and backend contracts. The
programme is agreed for delivery; a sponsor, measurable outcome, requirements
baseline and approval of this design are not evidenced.

## Applicability and boundaries

Consider this platform for managed synchronous API interfaces, including
internal or partner access where appropriate. It is not a message broker,
workflow engine, API implementation or complete edge security architecture;
see the [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md).
The [AI gateway design](../ai/azure-ai-gateway-platform.md) specifies additional
AI-specific controls on API Management (APIM), not a separate offering
(APM-S05); feature availability varies by tier. The relationship does not require the two capabilities to share an instance.

Assume enterprise identity, connectivity, DNS, governance, telemetry and
backend services are supplied independently. Owners, existing estate,
baseline and target, data classification, regions, scale and service
expectations are unknown. Verify tiers, availability, limits and each required
feature for the chosen configuration before selection. Platform operators own
shared gateway configuration; backend and consumer teams own their APIs,
data, applications and end-to-end outcomes. These responsibilities are
recommended, not accepted.

### Platform service contract

| Contract element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised API consumers, API publishers and operators; gateway request/response, publishing and management interfaces. API specifications, versions, protocols, eligibility and administrative interfaces TBD. | Platform and consumer owners; agreement missing. |
| Variants and prerequisites | Shared or isolated gateway; private or approved public paths are candidates, not supported offerings. Consumer supplies API owner, backend contract, classification, traffic, authentication and recovery needs. | Platform, network, security and backend owners; support unverified. |
| Service expectations | Availability, latency, throughput, support hours, onboarding time, RTO, RPO and retention TBD. | Service owner; no SLO or support agreement. |
| Ownership and boundaries | Platform manages gateway controls and change; consumer owns usage and application security; backend owner owns service and data; enterprise teams provide dependencies. Provider escalation TBD. | Roles and hand-offs unaccepted. |

## Requirements and traceability

Local requirements are design needs derived from the programme and guardrails,
not additional approved enterprise obligations. Source suffixes below refer to
APM-S IDs; acceptance criteria are unverified unless specified.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| APM-S01 | [Programme](../../../TODO.md), agreed for delivery 2026-12-08, and task request | Scope only; approval record and versioned service requirements not supplied. |
| APM-S02 | [Domain register](../../capabilities/azure-domain-register.yaml) v1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository files read 2026-12-08; applicability below. |
| APM-S03 | [API Management key concepts](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts) | Opened and checked 2026-12-08 for APIM platform scope. No tier, policy or security claim verified by this citation. |
| APM-S04 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md); [integration patterns](../../patterns/integration/README.md) | ADR Recommended; no pattern for this service; none deployable. |
| APM-S05 | [AI gateway capabilities](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities) | Opened and checked 2026-12-08; AI gateway is not a separate offering and availability varies by tier. |
| APM-S06 | [Trusted service connectivity retirement](https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/trusted-service-connectivity-retirement-march-2026) | Checked 2026-12-08; gateway trusted service access ended after 15 March 2026. |
| APM-S07 | [Analytics dashboard retirement](https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/analytics-dashboard-retirement-march-2027) | Checked 2026-12-08; retirement on 15 March 2027 for classic tiers. |

| Requirement ID | Need and source | Acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| APM-R01 | Publish reusable API and management contracts (S01, S03) | Eligible consumers, versions and interface contract TBD | APM-D01; pattern missing | Compatibility and onboarding tests missing; platform owner. |
| APM-R02 | Bound network, identity and transport access (S02) | GR-001/002 in scope; flow, access and TLS criteria TBD | APM-D02; pattern missing | Allowed/denied access, DNS and TLS tests missing; security and network owners. |
| APM-R03 | Manage availability, recovery and change (S01) | SLO, RTO/RPO and rollback criteria TBD | APM-D03; pattern missing | Dependency failure and recovery exercises missing; operations owner. |
| APM-R04 | Govern demand, performance and cost (S01, S02) | Capacity, latency, budget and GR-003 values TBD | APM-D04; pattern missing | Load and cost reconciliation missing; platform and FinOps owners. |
| APM-R05 | Operate, monitor and evidence controls (S01, S02) | Signals, retention, support and review criteria TBD | APM-D03–D04; lifecycle controls below | Control tests, operational acceptance and incident exercise missing; engineering and operations. |

| Artefact or record | Revision and provenance | Related IDs and owner action |
| --- | --- | --- |
| APM-R01–R05, APM-D01–D04 | This design v0.1; canonical local recommendations, enterprise authority unverified | Platform owner to agree requirements and choices. |
| ADR-0001 and GR-001–003 | Repository files; working-tree revision unrecorded; ADR Recommended | R02, R04–R05; security and policy owners verify scope and evidence. |
| Patterns and implementation | APM-S02 register v1 and APM-S04 index; no APIM golden component identified | R01–R05; engineering to identify versioned component and entrypoint. |
| Tests and evidence | No APIM test results, deployment or operating records identified | R01–R05; engineering and operations to supply revision-specific records. |

No shared machine-readable traceability model was identified; repository
owner to confirm source of truth and revisions. Links do not prove enforcement.

## Platform architecture

### Topology and flows

**Diagram placeholders:** produce context and logical trust-boundary
views for platform architects, then a deployment view only when placement is
known. Follow the [diagram standard](../../diagrams/README.md): show external
consumers, API publishers and operators; recommended APIM gateway and management
interfaces; backend APIs, identity, network/DNS, telemetry and governance.
Show directional request, response, management and telemetry flows, consumer,
gateway, backend and administrator trust boundaries, unknown regions, and
recommended versus external elements. Include the optional AI control boundary
from the [AI gateway design](../ai/azure-ai-gateway-platform.md); do not depict a
separate Azure AI gateway service or an unverified deployment. Editable source
and render are missing.

Recommended flow: a consumer crosses the ingress and authorisation boundary to
the gateway; the gateway applies agreed controls and calls a separately owned
backend across its own identity and network boundary; responses return to the
consumer. Publishers and operators change configuration through a separate
management boundary. Operational signals cross into enterprise monitoring.
Implementation, exact policy execution, order and scope, network paths and
product support are unverified. No baseline or target deployment is evidenced.

### Components, standards and interfaces

| Building block | Platform role / requirements | Interface or dependency | Owner / evidence |
| --- | --- | --- | --- |
| APIM gateway and management | Shared API access, configuration and lifecycle, R01–R05 | Consumer and management APIs, API definitions and gateway policies; versions, supported protocols and feature scope TBD | Platform owner unassigned; S03 supports high-level scope only. |
| Consumers and backends | External callers and API providers, R01–R04 | Contract, identity, error semantics, backend availability and version compatibility | Consumer and backend owners; agreements missing. |
| Identity and connectivity | Separate caller, administrator and backend trust, R02 | Enterprise identity, DNS, routes, certificates and permitted paths; support unverified | Identity and network owners. |
| Telemetry and governance | Operations and cost, R04–R05 | External monitoring, policy scopes, cost allocation and incident routing | Operations and governance owners; integration missing. |

Standards: GR-002 requires approved encrypted transport and prefers managed
identity where supported; GR-001 supplies conditional private access defaults.
Neither establishes APIM feature support. Verify actual methods and versions.

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner supplies placement and governance scopes; platform agrees regional and failure domains. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding. |
| Identity | Identity owner supplies lifecycle; API owner authorises callers and backend access; platform scopes administration. | Supported authentication methods and roles unverified. |
| Networking | Network owner supplies DNS, routes and ingress/egress; platform and backend owners test paths. | Private access, public access settings and tier compatibility unverified. |
| Governance | Governance owner agrees tags, exceptions and policy scope; platform maintains inventory. | Assignment, tag support and attribution unverified. |
| Monitoring | Monitoring owner provides collection, retention and escalation; platform triages gateway, backend owner triages backend. | Signal coverage and hand-offs TBD. |

## Technical design and decisions

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| APM-D01 | R01, R04 | Shared API governance with separately versioned consumer and backend contracts; isolation per trust or service need may instead be preferable. Sharing reduces duplication but increases blast radius. | Recommended; platform owner unassigned. |
| APM-D02 | R02 | Document flows, separate caller, operator and backend permissions, use encrypted transport and prefer supported managed identities. Apply GR-001 defaults conditionally; assess public exposure through approved exception. Private paths add DNS and operations dependencies. Give the gateway network line of sight to each backend through a private endpoint, network rule or network security perimeter. Do not rely on trusted service firewall bypass: after 15 March 2026 it no longer works from the gateway to Storage, Key Vault, Service Bus, Event Hubs or Container Registry (APM-S06). | Recommended; security and network owners. ADR-0001 is Recommended. |
| APM-D03 | R01, R03, R05 | Version and review configuration; plan dependency failure, recovery and rollback before onboarding. Central change control improves consistency but slows releases. | Recommended; operations owner. |
| APM-D04 | R04–R05 | Meter and monitor demand, errors, capacity and cost; assess request admission and isolation per consumer. Limits can protect shared capacity but can reject legitimate calls. | Recommended; platform and FinOps owners. |

For each published API, recommend an owned specification and version, documented
caller and backend authentication, transport, error and timeout contracts,
and reviewed admission rules. Review control scope, inheritance and ordering,
including whether a publisher can bypass a shared rule; test both permitted and
denied requests and failure behaviour. Feature and policy semantics are
unverified. A subscription credential, if used, must not be assumed to provide
complete authentication or authorisation; the security owner must assess the
entire access path.

These are not accepted ADRs. Consequential topology, ownership and recovery
choices may require an ADR in the [catalogue](../../adrs/README.md).
Exceptions require scope, reason, risk, compensating controls, accountable
approver, review or expiry and dated approval; none is evidenced.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared APIM | R01–R05, D01 | Common API governance; shared failure, capacity, administration and cost allocation need assessment. |
| Separate APIM instances | R02–R04, D01–D02 | Candidate for distinct trust, operational or compliance boundaries; more overhead and cost. No selection. |
| Direct backend access | R01–R02, D01 | May avoid a gateway hop for a narrowly scoped interface; shifts access, governance and monitoring to the backend and requires review. |
| AI gateway capability | R01–R05, D01 | APIM AI-specific control profile, not another service; [AI design](../ai/azure-ai-gateway-platform.md) adds provider and token boundaries. |

## Security and threat model

Assets include API contracts, credentials, configuration, request/response
data and logs. A formal threat model and risk acceptance are missing; security
owner to assess caller/gateway, gateway/backend, management and monitoring
boundaries. Mitigations are recommendations, not verified APIM behaviour.

| Risk ID | Requirement / control | Mitigation and owner | Tests / evidence | Residual risk |
| --- | --- | --- | --- | --- |
| APM-T01: unauthorised callers or backend access | R02; GR-001/002 | Separate identities, least privilege and approved flows; security and identity owners. | Allowed/denied caller, backend and admin tests missing. | Compromise or misconfiguration; acceptance unverified. |
| APM-T02: data or secrets exposed in transit, configuration or logs | R02, R05; GR-002 | Encrypt paths, restrict secrets, classify and minimise telemetry; security and data owners. | TLS, credential lifecycle and log inspection missing. | Provider and endpoint settings unverified. |
| APM-T03: policy bypass, malicious change or shared-service exhaustion | R03–R05; GR-001 where applicable | Review configuration, detect drift and plan admission, incident and recovery; platform and operations. | Bypass, load, drift and recovery tests missing. | Common failure domain and risk acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Fit, dependencies and gap |
| --- | --- | --- |
| R01–R05 | [Integration pattern index](../../patterns/integration/README.md): no pattern for this service; none deployable | No APIM golden component or supported variants; engineering to establish parameters, dependencies and controls. |
| R02 | [VNet pattern](../../patterns/networking/virtual-network.md): planned | Optional network building block only; not an APIM pattern or proof of isolation. |

## Well-Architected Framework and evidence

Platform lens, not certification. [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
were opened and checked 2026-12-08. S03 supports high-level APIM scope
only.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | R03, D03 | Gateway and backend dependencies can fail independently; recovery topology, objectives and exercise missing. |
| Security | R02, D02 | Segmentation and least privilege add complexity; policy behaviour and threat review missing. |
| Cost Optimization | R04, D04 | Sharing can reduce duplication but needs allocation and capacity forecasts; pricing and tier unverified. |
| Operational Excellence | R03, R05, D03 | Central control requires change, incident, certificate and ownership processes; runbooks absent. |
| Performance Efficiency | R04, D04 | Controls add processing and may affect latency; limits, capacity and load evidence absent. |

Request evidence-verifier review of all relevant service features, policy
behaviour, tiers, region, networking, security, limits and availability before
selection; no independent review is claimed.

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence / action |
| --- | --- | --- | --- |
| Onboarding | Review API contract, access, capacity, controls and support boundary. | Supply owner, backend, classification, expected traffic and compatibility tests. | Eligibility and acceptance unverified. |
| Operations | Monitor errors, capacity, policy changes, certificates and costs; coordinate incident, recovery and provider escalation. | Backend and consumer owners monitor their services and respond to shared incidents. | Alerts, retention, runbooks and objectives TBD. On classic tiers, plan Azure Monitor workbooks: the built-in analytics dashboard and reports retire on 15 March 2027 (APM-S07). |
| Change and transition | Assess API, policy and dependency versions; stage changes, communicate and agree rollback triggers. | Test compatibility, cutover and recovery. | Migration plan and approval missing; if rollback cannot restore state, agree forward recovery. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, expiry and review; agree notice and retirement plan. | Risk owner accepts explicitly; consumers migrate. | No exception or notice period approved. |
| Offboarding | Revoke access, remove configuration and retire resources after authorised retention review. | Confirm dependencies and data disposal authorisation. | Runbook and evidence missing. |

## Deployment and guardrails

| Requirement | Pattern / component | Root, inputs and dependencies | Evidence / owner |
| --- | --- | --- | --- |
| R01–R05 | No APIM pattern or module identified; the register's integration module path is Event Hubs, not APIM. | No runnable APIM root or Terragrunt unit identified. Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md), currently scaffolding. Identity, networking, telemetry and governance are external. | Versions, region, inputs, state/backend ownership and tests TBD; engineering and repository owner. |

The register lists GR-002 and GR-003 for integration; GR-001 applies to
workload and shared network paths in scope. The
[policy inventory](../../../infra/policy-as-code/README.md) describes partial
ACR controls; repository inspection also identified VNet GR-003 controls.
Neither establishes APIM coverage.

| Requirement / guardrail intent | Checkov | OPA and unit tests | Azure Policy / assignment | Coverage and action |
| --- | --- | --- | --- | --- |
| R02 / GR-001: approved network paths | No APIM check identified. | No APIM policy or tests identified. | No APIM-specific definition or assignment evidence identified. | Network owner tests paths and DNS; policy owner assesses coverage. |
| R02 / GR-002: encryption, TLS and identity | No APIM check identified. | No APIM policy or tests identified. | No APIM-specific definition or assignment evidence identified. | Security and policy owners verify service support and actual paths. |
| R04 / GR-003: cost tags | No APIM check identified. | No APIM policy or tests identified. | No APIM-specific definition or assignment evidence identified. | FinOps and policy owners verify taggability, effective values and allocation. |

No APIM control test command, result, tested revision or live assignment is
available. Coordinate implementation and policy gaps through repository owner;
file existence does not prove equivalence or enforcement.

## Promotion gates and acceptance

Recommended gates are subject to repository owner agreement; all remain open.

| Gate | Evidence prompt | Accountable reviewers / outcome |
| --- | --- | --- |
| Design review | Scope, requirements, contract and risks reviewed. | Architect and platform owner; unverified. |
| Architecture approval | Choices, threat model, exceptions and responsibilities accepted separately. | Architecture, security, engineering and operations; no acceptance. |
| Deployable | Versioned component, entrypoint, controls, tests, dependencies and runbooks verified. | Engineering, security and operations; no acceptance. |
| Environment authorisation | Separate live configuration, assignment, connectivity and operational handover evidence. | Environment, security and operations owners; no authorisation. |

Architecture approval, deployability and environment deployment are distinct.

## Validation checklist

- [ ] Agree sourced requirements, criteria, provenance, decisions and contract.
- [ ] Verify interfaces, dependencies, trust boundaries and threat model.
- [ ] Review all WAF pillars, source claims, capacity and recovery.
- [ ] Verify patterns, roots, guardrail lifecycle and revision-specific tests.
- [ ] Accept operational lifecycle, gates and environment-specific evidence.

No product tests, live Azure checks, control tests, formal review or rendered
diagrams were run. On 2026-12-08 local Markdown targets in both new designs and
their indexes were enumerated and checked against repository views and file
listings; no automated link checker or external link check was available.
Exact tested repository revision is unrecorded.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| APM-O01 | R01–R05 | Agree consumers, baseline, targets, SLOs and service ownership. | Platform owner | Contract and requirements; open. |
| APM-O02 | R02–R04, D01–D02 | Verify feature, tier, region, API version, identity, networking, policy and limits; resolve topology. | Evidence verifier, platform and network owners | Primary-source review and design decision; open. |
| APM-O03 | R02–R05 | Complete threat model, control coverage, tests and risk acceptance. | Security, policy and engineering owners | Versioned evidence and review; open. |
| APM-O04 | R03–R05 | Establish implementation, state, monitoring, recovery, cost and lifecycle runbooks. | Engineering, operations and FinOps owners | Tested procedures and acceptance; open. |
| APM-O05 | R01–R05 | Agree gates, traceability source and diagram ownership. | Repository owner and architect | Review records and figures; open. |

## Related artefacts and sources

- [AI gateway platform](../ai/azure-ai-gateway-platform.md) and [Foundry platform](../ai/microsoft-foundry-platform.md): distinct platform boundaries.
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md);
  [integration patterns](../../patterns/integration/README.md); no APIM service guide identified.
- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended;
  [GR-001](../../guardrails/GR-001-network-isolation.md),
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md),
  [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- [APIM key concepts](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts),
  checked during authoring 2026-12-08; [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars), opened and checked 2026-12-08.
