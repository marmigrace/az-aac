---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Event Hubs streaming platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; a service module exists; not deployable or verified in Azure |
| Version | 0.2 |
| Domain | Integration; networking, security, governance and management dependencies |
| Owner | Platform service owner recommended; appointment unverified |
| Last reviewed | 2026-12-08, repository context; product overview checked during authoring |

## Business need and platform outcome

The [programme](../../../TODO.md) requests a reusable Event Hubs streaming
platform (EH-S01). The recommended outcome is a governed shared interface for
eligible producers and stream consumers, with explicit platform and consumer
boundaries. Microsoft describes Event Hubs as an event streaming platform
in EH-S03. A business sponsor, estate, baseline, target and measurable outcomes
are unverified. Programme agreement is not approval of this design.

## Applicability and boundaries

Consider this platform for event streaming; assess brokered messaging
separately using the [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
and [Service Bus design](azure-service-bus-messaging-platform.md). The platform
recommends shared service configuration and operating interfaces, not an
analytics pipeline, workload solution, event schema or business workflow.
Consumers own event interpretation, processing, business recovery and
end-to-end validation.

Assume consumers can supply data classification, traffic and access needs;
enterprise teams can provide landing-zone placement, identity, network,
governance and monitoring. Service, tier, regional availability, limits and
client compatibility must be verified for the intended context. Platform and
dependency owners must confirm these inputs; without them placement, price
and service expectations cannot be agreed.

Onboarding constraint (EH-S05): `WindowsAzure.ServiceBus` was retired for
Event Hubs on 30 September 2026. `Microsoft.Azure.EventHubs` and the Java
`com.microsoft.azure:azure-eventhubs` library are legacy. Require consumers to
use current SDKs.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload producers submit events and consumer teams read streams; operators manage the platform. Protocols, API/client versions, eligibility and onboarding interface are unverified. | Platform and consumer owners; agreement missing. |
| Variants and prerequisites | Shared and separately isolated streaming services are candidates, not supported commitments. Consumers provide classification, access, rate and retention needs; enterprise identity, network and governance are external. Tier and regional support are unverified. | Platform, network, identity and consumer owners; evidence missing. |
| Service expectations | Availability, support hours, response times, delivery and ordering expectations, capacity, retention, replay needs, RTO and RPO are TBD. No service commitment is offered. | Service owner; agreement missing. |
| Ownership | Platform recommends service administration and shared operations; consumers own processing, progress tracking and payloads; enterprise teams provide dependencies. Provider escalation and exact hand-offs are TBD. | Roles recommended, not assigned. |

## Requirements and traceability

EH-S01 establishes the requested scope, not approved enterprise service
requirements. The following needs are derived design prompts; their authority
and acceptance criteria require owner agreement. Guardrails are repository
requirements, conditional on their scope, not evidence of enforcement.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| EH-S01 | [Programme](../../../TODO.md), agreed for delivery 2026-12-08, and task request | Scope only; no versioned enterprise requirements record supplied. |
| EH-S02 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository files; applicability assessed below, revision unverified. |
| EH-S03 | [Event Hubs overview](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-about) | Opened and checked 2026-12-08; supports event streaming. |
| EH-S04 | [Domain register](../../capabilities/azure-domain-register.yaml) and [integration patterns](../../patterns/integration/README.md) | Register v1; Event Hubs module exists; [guidance pattern](../../patterns/integration/private-event-hubs.md), not deployed. |
| EH-S05 | [Event Hubs SDKs](https://learn.microsoft.com/en-us/azure/event-hubs/sdks) | Opened and checked 2026-12-08; current, legacy and retired client libraries. |
| EH-S06 | [Reliability in Event Hubs](https://learn.microsoft.com/en-us/azure/reliability/reliability-event-hubs), [geo-replication](https://learn.microsoft.com/en-us/azure/event-hubs/geo-replication) and [geo-disaster recovery](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-geo-dr) | Opened 2026-12-08; ordering, zones and regional recovery. |
| EH-S07 | [Quotas](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas), [features](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-features) and [scalability](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-scalability) | Opened 2026-12-08; tiers, limits, partitions, retention and checkpoints. |
| EH-S08 | [Entra authorisation](https://learn.microsoft.com/en-us/azure/event-hubs/authorize-access-azure-active-directory), [shared access signatures](https://learn.microsoft.com/en-us/azure/event-hubs/authenticate-shared-access-signature) and [private endpoints](https://learn.microsoft.com/en-us/azure/event-hubs/private-link-service) | Opened 2026-12-08; identity and private connectivity. |
| EH-S09 | [Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-hubs) | Opened 2026-12-08; recommendations, with errors and conflicts recorded in the [recommendation register](../../recommendations/event-hubs.yaml). |

| Requirement ID | Need and source | Acceptance criteria | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| EH-REQ-001 | Provide streaming interfaces and ownership (EH-S01, EH-S03) | Eligible consumers, versions and contract TBD | Contract, EH-DEC-001; [pattern](../../patterns/integration/private-event-hubs.md): guidance, not deployed | Consumer access and interface tests missing; platform owner. |
| EH-REQ-002 | Control paths and protect events and access (EH-S01, EH-S02) | GR-001/002 by scope; flows, access and encryption criteria TBD | EH-DEC-002; [pattern](../../patterns/integration/private-event-hubs.md): guidance, not deployed | Positive and negative access, network and protection evidence missing; security and network owners. |
| EH-REQ-003 | Provide operable and recoverable service (EH-S01) | Availability, delivery, retention, replay needs, RTO, RPO and escalation TBD | EH-DEC-003; [pattern](../../patterns/integration/private-event-hubs.md): guidance, not deployed | Failure and recovery exercises and operational acceptance missing; operations owner. |
| EH-REQ-004 | Manage capacity, performance and cost (EH-S01, EH-S02) | Event rates, throughput, latency, budget and approved GR-003 values TBD | EH-DEC-004; [pattern](../../patterns/integration/private-event-hubs.md): guidance, not deployed | Load and cost reconciliation missing; platform and finance owners. |
| EH-REQ-005 | Trace changes, controls and evidence (EH-S01, EH-S02) | Review gates and version-specific evidence TBD | EH-DEC-005; deployment and guardrails | Engineering, security and operations reviews missing. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and EH-DEC-001–005 | This design v0.2, derived from EH-S01–04; enterprise authority unverified | EH-REQ-001–005; service owner to agree criteria and decision rights. |
| Pattern and component | EH-S04 register v1 and pattern index; [`infra/terraform/modules/integration/event-hubs/`](../../../infra/terraform/modules/integration/event-hubs/README.md) exists and is not versioned | EH-REQ-001–005; engineering to agree a revision. |
| Guardrails and controls | EH-S02 repository files; working-tree revision unverified; [control inventory](../../../infra/policy-as-code/README.md) | EH-REQ-002, 004–005; policy owner to establish applicable coverage. |
| Deployment, tests and evidence | [Single-service root](../../../infra/terraform/examples/event-hubs/README.md) and mock-provider tests exist; no tested revision or Azure results; [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold | EH-REQ-001–005; engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed cross-artefact source
of truth was identified. Repository owner to confirm provenance and revision;
links and IDs do not prove implementation.

## Platform architecture

### Topology and flows

**Diagram placeholders:** create a logical context view for platform
architects and, after placement is agreed, a separate deployment view. Show
recommended service and external boundaries, producer-to-platform and
platform-to-consumer event flows, management and control paths, identities,
regions, connectivity, trust transitions and monitoring. Mark unknown,
external and recommended elements; do not imply deployment. Editable source and
render are pending; follow the [diagram standard](../../diagrams/README.md).

Recommended logical flow, not implementation:

1. A consumer-owned producer crosses a network and authorisation boundary to
   submit events to the platform's streaming interface.
2. Consumer-owned readers access permitted event streams, track their own
   processing progress and manage downstream failures. The mechanism and
   persistence of progress require design and product verification.
3. Operators cross a separate management boundary to configure and maintain
   the service. Enterprise identity, network, governance and monitoring
   dependencies are external.

Documented product behaviour that shapes this design:

- Ordering applies only within a partition, so consumers must not assume order
  across an event hub (EH-S06).
- Tiers differ in partitions, retention, consumer groups and features. Basic has
  no private endpoints. Basic and Standard partition counts are fixed at
  creation, and Premium and Dedicated counts can only increase (EH-S07, EH-S08).
- Consumers read by position within the retention period. For AMQP, checkpoints
  are the consumer's job (EH-S07).
- Zone redundancy is automatic in supported regions, although other Microsoft
  pages limit the tiers. In the Dedicated tier, zones are supported only with at
  least three capacity units. Regional recovery is manual: geo-replication
  (Premium and Dedicated) copies events, while metadata geo-disaster recovery
  does not. With asynchronous replication, a forced promotion can lose data that
  cannot be recovered; synchronous replication does not carry that loss
  (EH-S06).

None of this is verified in a deployment, and it is not a service guarantee for
consumers. Delivery expectations, client protocol compatibility and the chosen
configuration remain unverified. Baseline and target topology, including
regions and isolation, are unverified.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Event Hubs streaming service | Recommended shared event streaming interface, EH-REQ-001–005 | Stream ingestion and consumption; EH-S03. Resource arrangement and client versions TBD. | Platform owner unassigned; no deployed evidence. |
| Producer and stream reader | External workload integration, EH-REQ-001, 003–004 | Event contract, processing progress and failure handling supplied by consumer | Consumer owner unassigned; compatibility unverified. |
| Identity and connectivity | Access and network boundary, EH-REQ-002 | External identity, permissions, routes and DNS zone; the module creates the private endpoint; untested in Azure | Identity and network owners unassigned. |
| Telemetry and governance | Operations and cost, EH-REQ-003–005 | External alerting, cost allocation, policy and incident processes | Operations and governance owners unassigned. |

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner provides placement and scopes; platform owner agrees dependencies. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding only. |
| Identity | Identity owner supplies lifecycle and access; platform owner requests scoped permissions, consumer uses approved identity. | Microsoft documents Entra data roles at namespace, event hub or consumer group scope, and SAS can be disabled (EH-S08). Client support and assignments unverified. |
| Networking | Network owner supplies approved paths, routing and DNS; consumer validates its path. | Private endpoints and disabling public access are documented for Standard and higher (EH-S08). Paths and DNS are untested. |
| Governance | Governance owner agrees policy scope, tags, exceptions and review. | Assignments, supported resource types and effects unverified. |
| Monitoring | Operations owner agrees signals, retention, alerts and incident routes; consumers supply responders. | An untested [runbook](../../runbooks/event-hubs.md) lists signals. Integration, thresholds and routes are not set. |

These are recommended responsibilities, not assigned owners or implemented
enterprise integrations.

## Technical design and decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| EH-DEC-001 | EH-REQ-001 | Recommend a shared streaming contract with separately governed producers and readers; central ownership aids consistency but introduces shared dependencies. | Recommended; EH-S03; contract and isolation unapproved. | Platform owner unassigned. |
| EH-DEC-002 | EH-REQ-002 | Recommend least-privilege access and documented network paths; evaluate private access conditionally under GR-001. Isolation adds dependency and cost. | Recommended; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended, not accepted; product support documented (EH-S08), not tested. | Security and network owners unassigned. |
| EH-DEC-003 | EH-REQ-003 | Agree recovery, retention, replay needs and consumer progress responsibilities before onboarding; protection costs and consumer complexity depend on choices. | Recommended; recovery options documented (EH-S06, EH-S07), but none is selected, designed or exercised. | Operations owner unassigned. |
| EH-DEC-004 | EH-REQ-004 | Forecast event rates and allocate shared costs; isolation and capacity choices may increase expenditure. | Recommended; no measurements or budget. | Platform and finance owners unassigned. |
| EH-DEC-005 | EH-REQ-005 | Require versioned engineering, control and operational evidence before promotion. | Recommended; a service module exists, with no approval or Azure evidence. | Engineering owner unassigned. |

Consequential placement, isolation and recovery choices may need an ADR;
the [ADR catalogue](../../adrs/README.md) contains no accepted integration
decision. Exceptions require scope, rationale, risk, compensating controls,
accountable approver, review or expiry and dated approval; none is evidenced.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared streaming service | EH-REQ-001–004, EH-DEC-001 | Recommended candidate for common governance; contention, isolation and allocation require assessment. |
| Separately operated streaming services | EH-REQ-002–004, EH-DEC-001 | Candidate for differing trust or ownership needs; more operations and potential cost. No selection. |
| Brokered messaging platform | EH-REQ-001, EH-DEC-001 | Consider [Service Bus](azure-service-bus-messaging-platform.md) for a messaging need; stream and message semantics must be assessed rather than assumed equivalent. |

## Security and threat model

Assets include event content, access credentials, service configuration,
consumer progress records and telemetry. Trust boundaries are
producer/service, reader/service, operator/management and external dependency
paths. A formal threat model and risk acceptance are missing; security owner
to lead assessment.

| Risk ID | Requirement and control | Recommended mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| EH-TH-001: unauthorised event access or injection | EH-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Restrict identities and paths; security, identity and network owners. | Permitted/denied access and path tests missing. | Compromise or misconfiguration; acceptance and owner unverified. |
| EH-TH-002: event exposure in transit or at rest | EH-REQ-002, GR-002 | Assess classification, encryption, key lifecycle and transport; security and data owners. | Configuration and endpoint verification missing. | Minimum TLS and encryption at rest are documented; customer-managed keys need Premium or Dedicated and a new or empty namespace. Residual exposure not assessed. |
| EH-TH-003: misconfiguration, outage, excessive traffic or lost progress | EH-REQ-003–005; applicable GR-001 and GR-003 | Change review, alerts, capacity and recovery planning; platform, consumer and operations owners. | Incident and recovery exercises missing. | Shared-service and consumer impact; risk acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| EH-REQ-001–005 | [Private Event Hubs](../../patterns/integration/private-event-hubs.md), guidance: module exists, not deployed | Single-region Standard or Premium only. No diagnostic settings, customer-managed key or TLS 1.3. Engineering owner to validate it for the intended configuration. |

## Well-Architected Framework and evidence

This is a platform design lens, not certification. The
[five-pillar reference](https://learn.microsoft.com/azure/well-architected/pillars)
was opened and checked 2026-12-08. EH-S03 and EH-S05 to EH-S09 are the product
sources opened; behaviour they do not cover needs verification. Service guide
items are answered in the
[recommendation register](../../recommendations/event-hubs.yaml).

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | EH-REQ-003, EH-DEC-003 | Zone and regional options are documented (EH-S06); availability targets, delivery expectations and regional design are not decided. Consumers own business recovery and progress. |
| Security | EH-REQ-002, EH-DEC-002 | Identity and private access are documented (EH-S08); isolation and a threat review are outstanding. Private paths add dependencies. |
| Cost Optimization | EH-REQ-004, EH-DEC-004 | Tier, capacity and separation affect cost. A move from Standard to Premium needs a new namespace. Pricing was not checked and allocation is not designed. |
| Operational Excellence | EH-REQ-003, 005; EH-DEC-003, 005 | Shared monitoring and change control add coordination; the runbook is untested and escalation is missing. |
| Performance Efficiency | EH-REQ-004, EH-DEC-004 | Event rates, limits, processing lag and consumer scaling need representative testing; no benchmark exists. |

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree interface, isolation, access and support; assess capacity. | Supply owner, classification, rates, retention, semantics and test needs; validate integration. | Contract, supported clients and acceptance missing. |
| Operations | Monitor service, capacity, cost and incidents; coordinate recovery and provider escalation. | Monitor processing progress and business failures; own downstream escalation and recovery. | Untested [runbook](../../runbooks/event-hubs.md); support hours, targets and recovery exercise missing. |
| Change and transition | Assess version, dependency and control impact; communicate, plan migration and rollback with triggers. | Test compatibility, progress handling and cutover; agree impact. | Baseline, migration plan and approval missing; if events or progress cannot be reversed, agree forward recovery before change. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, expiry and review; publish retirement plan. | Accept owned risk and migrate by an agreed date. | No exception, notice period or retirement approved. |
| Offboarding | Revoke access and retire resources only after authorised retention/disposal checks. | Confirm dependencies, data ownership and disposal authorisation. | Process and evidence missing. |

## Deployment and guardrails

The [private Event Hubs pattern](../../patterns/integration/private-event-hubs.md)
has a [service module](../../../infra/terraform/modules/integration/event-hubs/README.md)
and [single-service root](../../../infra/terraform/examples/event-hubs/README.md).
Neither has been planned or deployed against Azure, and there is no Terragrunt
entrypoint. Cross-domain composition belongs only in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
currently scaffolding. State/backend and dependency owners are not agreed;
engineering and repository owner must agree them.

| Requirement | Pattern and component | Root and dependencies | Evidence and owner |
| --- | --- | --- | --- |
| EH-REQ-001–005 | [Pattern](../../patterns/integration/private-event-hubs.md) and Event Hubs service module. | Single-service root; identity, network, telemetry and governance external. | Mock-provider tests only; no Azure evidence; engineering owner. |

The register lists GR-002 and GR-003 for integration. GR-001 also applies to
workload and shared network paths in scope; private endpoints need Standard or
higher (EH-S08). Microsoft built-in policy definitions exist for Event Hubs
([policy reference](https://learn.microsoft.com/en-us/azure/event-hubs/policy-reference));
none is mapped or assigned here. Existing ACR and VNet
controls are not Event Hubs controls. The
[guardrail coverage register](../../guardrails/coverage.yaml), entry
`integration/event-hubs`, records which controls exist and their gaps.

| Requirement and guardrail intent | Action |
| --- | --- |
| EH-REQ-002, GR-001: approved paths and conditional private access | Network owner tests paths and DNS; policy and engineering owners assess lifecycle controls. |
| EH-REQ-002, GR-002: encryption, transport and identity | Security and policy owners verify product capabilities, controls and endpoint settings. |
| EH-REQ-004, GR-003: cost-allocation tags | Governance and engineering verify taggable resources, values and cost attribution. |

Inventory: [policy-as-code](../../../infra/policy-as-code/README.md); repository
files are not proof of assignment or runtime compliance.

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
revision is unverified. EH-S03, EH-S05 and the five-pillar URL were opened
and checked 2026-12-08. EH-S06 to EH-S09 were added from a documentation check
on the same date. No Azure operations or review acceptance are evidenced.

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
| EH-OPEN-001 | EH-REQ-001–005 | Agree requirements, service contract, owners, regions, baseline, targets and decision rights. | Service and repository owners | Owner agreement missing; open. |
| EH-OPEN-002 | EH-DEC-001–004 | Confirm the documented behaviour (EH-S06 to EH-S09) for the intended tier, region and clients; resolve the recorded Microsoft conflicts; check SLA, pricing, region availability, Schema Registry and Kafka compatibility. | Platform architect and evidence-verifier | Core sources opened 2026-12-08; listed checks open. |
| EH-OPEN-003 | EH-REQ-002, EH-TH-001–003 | Complete threat model, flow validation, controls and risk acceptance. | Security, network and policy owners | Assessment and tests missing; open. |
| EH-OPEN-004 | EH-REQ-001–005 | Agree state, controls, operational plans and versioned Azure tests; resolve module gaps (diagnostic settings, customer-managed keys, TLS 1.3); coordinate cross-area work with repository owner. | Engineering and operations owners | Module and root exist; evidence missing; open. |
| EH-OPEN-005 | EH-REQ-005 | Produce diagrams and agree independent promotion reviews and source-of-truth revisions. | Architecture and repository owners | Diagrams and approvals missing; open. |

## Related artefacts and sources

- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md);
  its detailed product claims require independent source verification.
- [Identity platform design](../security/platform-identity-access.md),
  [private connectivity design](../networking/private-service-connectivity-platform.md)
  and [monitoring design](../management/azure-monitor-platform.md): recommended dependencies.
- [Private Event Hubs pattern](../../patterns/integration/private-event-hubs.md),
  guidance, with a Terraform module that is not deployed.
- [Operations and recovery runbook](../../runbooks/event-hubs.md), untested,
  and [Microsoft recommendations and our answer](../../recommendations/event-hubs.md).
- Microsoft publishes a Well-Architected service guide for Event Hubs (EH-S09).
  This repository has no Event Hubs workload composition.
