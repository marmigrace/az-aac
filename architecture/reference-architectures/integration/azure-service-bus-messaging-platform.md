---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Service Bus messaging platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration; networking, security, governance and management dependencies |
| Owner | Platform service owner recommended; appointment unverified |
| Last reviewed | 2026-12-08, repository context; product overview checked during authoring |

## Business need and platform outcome

The [programme](../../../TODO.md) requests a reusable Service Bus messaging
platform (SB-S01). The recommended outcome is a governed shared service through
which eligible teams can use queues or publish/subscribe messaging, with clear
platform and consumer boundaries. Microsoft describes those messaging models
in SB-S03. A business sponsor, estate, baseline, target and measurable outcomes
are unverified. Programme agreement is not approval of this design.

## Applicability and boundaries

Consider this platform for brokered message exchange; assess streaming
separately using the [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
and [Event Hubs design](azure-event-hubs-streaming-platform.md). The platform
recommends shared service configuration and operating interfaces, not an
application, business workflow or message schema. Consumers own message
content, processing, business recovery and end-to-end validation.

Assume consumers can supply data classification, traffic and access needs;
enterprise teams can provide landing-zone placement, identity, network,
governance and monitoring. Service, tier, regional availability, limits and
client compatibility must be verified for the intended context. Platform and
dependency owners must confirm these inputs; without them placement, price
and service expectations cannot be agreed.

Onboarding constraint (SB-S05): the SBMP protocol and the
`WindowsAzure.ServiceBus`, `Microsoft.Azure.ServiceBus` and
`com.microsoft.azure.servicebus` libraries were retired on 30 September 2026.
Require consumers to use `Azure.Messaging.ServiceBus` (.NET) or
`com.azure:azure-messaging-servicebus` (Java).

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload producers and receivers use a queue or publish/subscribe interface; operators manage the platform. Protocols, API/client versions, eligibility and onboarding interface are unverified. | Platform and consumer owners; agreement missing. |
| Variants and prerequisites | Queue and topic-based messaging are candidates, not supported commitments. Consumers provide classification, access and traffic requirements; external identity, network and governance dependencies must be agreed. Tier and regional support are unverified. | Platform, network, identity and consumer owners; evidence missing. |
| Service expectations | Availability, support hours, response times, delivery and ordering expectations, capacity, retention, RTO and RPO are TBD. No service commitment is offered. | Service owner; agreement missing. |
| Ownership | Platform recommends service administration and shared operations; consumers own processing and payloads; enterprise teams provide dependencies. Provider escalation and exact hand-offs are TBD. | Roles recommended, not assigned. |

## Requirements and traceability

SB-S01 establishes the requested scope, not approved enterprise service
requirements. The following needs are derived design prompts; their authority
and acceptance criteria require owner agreement. Guardrails are repository
requirements, conditional on their scope, not evidence of enforcement.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| SB-S01 | [Programme](../../../TODO.md), agreed for delivery 2026-12-08, and task request | Scope only; no versioned enterprise requirements record supplied. |
| SB-S02 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository files; applicability assessed below, revision unverified. |
| SB-S03 | [Service Bus overview](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-messaging-overview) | Opened and checked 2026-12-08; supports queues and publish/subscribe. |
| SB-S04 | [Domain register](../../capabilities/azure-domain-register.yaml) and [integration patterns](../../patterns/integration/README.md) | Register v1; no pattern for this service; none deployable. |
| SB-S05 | [Service Bus performance improvements](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-performance-improvements) | Opened and checked 2026-12-08; retired protocol and libraries, current SDKs and receive mode risk. |
| SB-S06 | [Message expiration](https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-expiration) | Checked 2026-12-08; expiry, dead-lettering and automatic entity deletion. |

| Requirement ID | Need and source | Acceptance criteria | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| SB-REQ-001 | Provide messaging interfaces and ownership (SB-S01, SB-S03) | Eligible consumers, versions and contract TBD | Contract, SB-DEC-001; no pattern | Consumer access and interface tests missing; platform owner. |
| SB-REQ-002 | Control paths and protect messages and access (SB-S01, SB-S02) | GR-001/002 by scope; flows, access and encryption criteria TBD | SB-DEC-002; no pattern | Positive and negative access, network and protection evidence missing; security and network owners. |
| SB-REQ-003 | Provide operable and recoverable service (SB-S01) | Availability, delivery, RTO, RPO, retention and escalation TBD | SB-DEC-003; no pattern | Failure and recovery exercises and operational acceptance missing; operations owner. |
| SB-REQ-004 | Manage capacity, performance and cost (SB-S01, SB-S02) | Demand, throughput, latency, budget and approved GR-003 values TBD | SB-DEC-004; no pattern | Load and cost reconciliation missing; platform and finance owners. |
| SB-REQ-005 | Trace changes, controls and evidence (SB-S01, SB-S02) | Review gates and version-specific evidence TBD | SB-DEC-005; deployment and guardrails | Engineering, security and operations reviews missing. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and SB-DEC-001–005 | This design v0.1, derived from SB-S01–04; enterprise authority unverified | SB-REQ-001–005; service owner to agree criteria and decision rights. |
| Pattern and component | SB-S04 register v1 and pattern index; no Service Bus pattern or component identified | SB-REQ-001–005; engineering to identify a component and revision. |
| Guardrails and controls | SB-S02 repository files; working-tree revision unverified; [control inventory](../../../infra/policy-as-code/README.md) | SB-REQ-002, 004–005; policy owner to establish applicable coverage. |
| Deployment, tests and evidence | No Service Bus entrypoint, test revision or results identified; [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold | SB-REQ-001–005; engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed cross-artefact source
of truth was identified. Repository owner to confirm provenance and revision;
links and IDs do not prove implementation.

## Platform architecture

### Topology and flows

**Diagram placeholders:** create a logical context view for platform
architects and, after placement is agreed, a separate deployment view. Show
recommended service and external boundaries, producer-to-service and
service-to-receiver flows, management and control paths, identities,
regions, connectivity, trust transitions and monitoring. Mark unknown,
external and recommended elements; do not imply deployment. Editable source and
render are pending; follow the [diagram standard](../../diagrams/README.md).

Recommended logical flow, not implementation:

1. A consumer-owned producer crosses a network and authorisation boundary to
   submit messages to a platform-managed messaging interface.
2. Consumer-owned receivers access their permitted queue or subscription
   interface and handle their own business processing and failures.
3. Operators cross a separate management boundary to configure and maintain
   the service. Enterprise identity, network, governance and monitoring
   dependencies are external.

The product behaviour relied on here is SB-S03's queue and
publish/subscribe capability, SB-S05's client retirements and receive mode
risk, and SB-S06's expiry behaviour. Other delivery, ordering, retries,
dead-letter handling, transactions, protocol, tier and recovery behaviour is
**unverified** for the intended configuration; do not infer guarantees.
Baseline and target topology, including regions and isolation, are unverified.

Check these data-loss risks for each entity at onboarding:

- Time to live: expired messages are dropped unless dead-lettering on message
  expiry is enabled (SB-S06).
- `AutoDeleteOnIdle`: a `CanNotDelete` lock does not stop an entity being deleted
  by this setting (SB-S06).
- Receive mode: `ReceiveAndDelete` risks losing messages (SB-S05). Use it only
  where the consumer owner accepts that loss.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Service Bus messaging service | Recommended shared broker, SB-REQ-001–005 | Queue and publish/subscribe; SB-S03. Resource arrangement and client versions TBD. | Platform owner unassigned; no deployed evidence. |
| Producer and receiver | External workload integration, SB-REQ-001, 003–004 | Message contract and error handling supplied by consumer | Consumer owner unassigned; compatibility unverified. |
| Identity and connectivity | Access and network boundary, SB-REQ-002 | External identity, permissions, routes and DNS; service-specific support unverified | Identity and network owners unassigned. |
| Telemetry and governance | Operations and cost, SB-REQ-003–005 | External alerting, cost allocation, policy and incident processes | Operations and governance owners unassigned. |

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner provides placement and scopes; platform owner agrees dependencies. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding only. |
| Identity | Identity owner supplies lifecycle and access; platform owner requests scoped permissions, consumer uses approved identity. | Auth methods, role scopes and managed-identity support unverified. |
| Networking | Network owner supplies approved paths, routing and DNS; consumer validates its path. | Service-specific private connectivity and public-access controls unverified. |
| Governance | Governance owner agrees policy scope, tags, exceptions and review. | Assignments, supported resource types and effects unverified. |
| Monitoring | Operations owner agrees signals, retention, alerts and incident routes; consumers supply responders. | Interfaces, integration and runbooks unverified. |

These are recommended responsibilities, not assigned owners or implemented
enterprise integrations.

## Technical design and decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| SB-DEC-001 | SB-REQ-001 | Recommend a shared broker contract with queue and publish/subscribe candidates; central ownership aids consistency but introduces shared dependencies. | Recommended; SB-S03; contract and isolation unapproved. | Platform owner unassigned. |
| SB-DEC-002 | SB-REQ-002 | Recommend least-privilege access and documented network paths; evaluate private access conditionally under GR-001. Isolation adds dependency and cost. | Recommended; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended, not accepted; product support unverified. | Security and network owners unassigned. |
| SB-DEC-003 | SB-REQ-003 | Agree recovery, delivery expectations and responsibility before onboarding; protection costs and consumer complexity depend on choices. | Recommended; no recovery design or exercise. | Operations owner unassigned. |
| SB-DEC-004 | SB-REQ-004 | Forecast demand and allocate shared costs; isolation and capacity choices may increase expenditure. | Recommended; no measurements or budget. | Platform and finance owners unassigned. |
| SB-DEC-005 | SB-REQ-005 | Require versioned engineering, control and operational evidence before promotion. | Recommended; no implementation or approval. | Engineering owner unassigned. |

Consequential placement, isolation and recovery choices may need an ADR;
the [ADR catalogue](../../adrs/README.md) contains no accepted integration
decision. Exceptions require scope, rationale, risk, compensating controls,
accountable approver, review or expiry and dated approval; none is evidenced.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared messaging service | SB-REQ-001–004, SB-DEC-001 | Recommended candidate for common governance; contention, isolation and allocation require assessment. |
| Separately operated messaging services | SB-REQ-002–004, SB-DEC-001 | Candidate for differing trust or ownership needs; more operations and potential cost. No selection. |
| Streaming platform | SB-REQ-001, SB-DEC-001 | Consider [Event Hubs](azure-event-hubs-streaming-platform.md) for a streaming need; message semantics and consumer requirements must be assessed rather than assumed equivalent. |

## Security and threat model

Assets include message content, access credentials, service configuration and
telemetry. Trust boundaries are producer/service, receiver/service,
operator/management and external dependency paths. A formal threat model and
risk acceptance are missing; security owner to lead assessment.

| Risk ID | Requirement and control | Recommended mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| SB-TH-001: unauthorised message access or injection | SB-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Restrict identities and paths; security, identity and network owners. | Permitted/denied access and path tests missing. | Compromise or misconfiguration; acceptance and owner unverified. |
| SB-TH-002: message exposure in transit or at rest | SB-REQ-002, GR-002 | Assess classification, encryption, key lifecycle and transport; security and data owners. | Configuration and endpoint verification missing. | Product support and residual exposure unverified. |
| SB-TH-003: misconfiguration, outage or abusive traffic | SB-REQ-003–005; applicable GR-001 and GR-003 | Change review, alerts, capacity and recovery planning; platform and operations owners. | Incident and recovery exercises missing. | Shared-service impact and risk acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| SB-REQ-001–005 | [Integration patterns](../../patterns/integration/README.md): no pattern for this service; none deployable | No golden Service Bus component or supported variant; engineering owner to recommend and validate one. |

## Well-Architected Framework and evidence

This is a platform design lens, not certification. The
[five-pillar reference](https://learn.microsoft.com/azure/well-architected/pillars)
was opened and checked 2026-12-08. SB-S03, SB-S05 and SB-S06 are the checked
product sources; other product-specific behaviour needs verification.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | SB-REQ-003, SB-DEC-003 | Recovery and delivery semantics, availability and regional design unverified; consumers own business recovery. |
| Security | SB-REQ-002, SB-DEC-002 | Isolation, identity and encryption require service-specific verification and a threat review; private paths add dependencies. |
| Cost Optimization | SB-REQ-004, SB-DEC-004 | Capacity and separation affect cost; pricing, tier and allocation unverified. |
| Operational Excellence | SB-REQ-003, 005; SB-DEC-003, 005 | Shared monitoring and change control add coordination; runbooks and escalation missing. |
| Performance Efficiency | SB-REQ-004, SB-DEC-004 | Demand, limits, latency and consumer scaling need representative testing; no benchmark exists. |

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree interface, isolation, access and support; assess capacity. | Supply owner, classification, traffic, semantics and test needs; validate integration. | Contract, supported clients and acceptance missing. |
| Operations | Monitor service, capacity, cost and incidents; coordinate recovery and provider escalation. | Monitor processing and business failures; own downstream escalation and recovery. | Runbooks, support hours, targets and recovery exercise missing. |
| Change and transition | Assess version, dependency and control impact; communicate, plan migration and rollback with triggers. | Test compatibility, message handling and cutover; agree impact. | Baseline, migration plan and approval missing; if data cannot be reversed, agree forward recovery before change. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, expiry and review; publish retirement plan. | Accept owned risk and migrate by an agreed date. | No exception, notice period or retirement approved. |
| Offboarding | Revoke access and retire resources only after authorised retention/disposal checks. | Confirm dependencies, data ownership and disposal authorisation. | Process and evidence missing. |

## Deployment and guardrails

No Service Bus pattern, component, runnable root or Terragrunt entrypoint was
identified. Cross-domain composition belongs only in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
currently scaffolding. State/backend, versions, inputs and dependency owners
are unverified; engineering and repository owner must agree them.

| Requirement | Pattern and component | Root and dependencies | Evidence and owner |
| --- | --- | --- | --- |
| SB-REQ-001–005 | No pattern for this service; none deployable ([integration pattern index](../../patterns/integration/README.md)) | No runnable Service Bus root identified; identity, network, telemetry and governance external. | No build, test or Azure evidence; engineering owner. |

The register lists GR-002 and GR-003 for integration. GR-001 also applies to
workload and shared network paths in scope; private endpoint and public-access
support must be checked for this service and chosen tier. Existing ACR and VNet
controls are not Service Bus controls. The following are gaps, not evidence
that a control passes or is assigned.

| Requirement and guardrail intent | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and action |
| --- | --- | --- | --- | --- |
| SB-REQ-002, GR-001: approved paths and conditional private access | No Service Bus check identified. | No Service Bus policy or tests identified. | No Service Bus definition or live assignment evidence identified. | Network owner tests paths and DNS; policy and engineering owners assess lifecycle controls. |
| SB-REQ-002, GR-002: encryption, transport and identity | No Service Bus check identified. | No Service Bus policy or tests identified. | No Service Bus definition or assignment evidence identified. | Security and policy owners verify product capabilities, controls and endpoint settings. |
| SB-REQ-004, GR-003: cost-allocation tags | No Service Bus check identified. | No Service Bus policy or tests identified. | No Service Bus definition or assignment evidence identified. | Governance and engineering verify taggable resources, values and cost attribution. |

Inventory: [policy-as-code](../../../infra/policy-as-code/README.md); repository
files and assignment are not proof of equivalent coverage. No control test
command, tested revision or result is available for this service.

## Promotion gates and acceptance

Recommended gates require agreement with the repository owner; all remain open.

| Gate | Required evidence | Accountable review and outcome |
| --- | --- | --- |
| Design review | Scope, sources, requirements, contract and open items reviewed. | Platform architect and service owner; unverified. |
| Architecture approval | Design, trade-offs, threat model and exceptions accepted. | Architecture, security, engineering and operations each review separately; no acceptance evidenced. |
| Deployable | Versioned component, entrypoint, controls, tests, dependencies and runbooks reviewed. | Engineering, security and operations separately; no acceptance evidenced. |
| Environment deployment and operational acceptance | Separate authorisation, live configuration, assignment, connectivity and recovery evidence for the intended environment. | Environment owner, security and operations separately; no authorisation or acceptance evidenced. |

Architecture approval does not require a live deployment and does not prove
deployability; deployability does not prove deployment or operational acceptance.

## Validation checklist

On 2026-12-08 the author compared the design's relative link targets with the
repository file inventory and inspected the template headings and pillar
coverage. No automated link checker or tests were run; the working-tree
revision is unverified. SB-S03, SB-S05 and the five-pillar URL were opened
and checked 2026-12-08. No Azure operations or review acceptance are evidenced.

- [ ] Agree sourced needs, criteria, contract, owners and traceability.
- [ ] Verify product support, interfaces, limits and region against Microsoft
  Learn; request evidence-verifier review for uncertain claims.
- [ ] Review threats, controls, exceptions and residual risk.
- [ ] Validate WAF trade-offs, patterns, deployment and guardrail lifecycle.
- [ ] Agree onboarding, migration, rollback, recovery and offboarding.
- [ ] Obtain separate architecture, security, engineering and operations reviews.

## Open items

| ID | Related IDs | Gap and action | Owner | Evidence and status |
| --- | --- | --- | --- | --- |
| SB-OPEN-001 | SB-REQ-001–005 | Agree requirements, service contract, owners, regions, baseline, targets and decision rights. | Service and repository owners | Owner agreement missing; open. |
| SB-OPEN-002 | SB-DEC-001–004 | Verify service-specific semantics, identity, connectivity, tier, availability, limits and recovery against primary sources for intended use; request evidence-verifier review. | Platform architect and evidence-verifier | Sources and review missing; open. |
| SB-OPEN-003 | SB-REQ-002, SB-TH-001–003 | Complete threat model, flow validation, controls and risk acceptance. | Security, network and policy owners | Assessment and tests missing; open. |
| SB-OPEN-004 | SB-REQ-001–005 | Define pattern, root, state, implementation, controls, operational plans and versioned tests; coordinate cross-area work with repository owner. | Engineering and operations owners | Evidence missing; open. |
| SB-OPEN-005 | SB-REQ-005 | Produce diagrams and agree independent promotion reviews and source-of-truth revisions. | Architecture and repository owners | Diagrams and approvals missing; open. |

## Related artefacts and sources

- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md);
  its detailed product claims require independent source verification.
- [Identity platform design](../security/platform-identity-access.md),
  [private connectivity design](../networking/private-service-connectivity-platform.md)
  and [monitoring design](../management/azure-monitor-platform.md): recommended dependencies.
- No Service Bus service guide, integration pattern or workload composition
  identified. SB-S03, SB-S05 and the five-pillar reference were opened and
  checked 2026-12-08.
