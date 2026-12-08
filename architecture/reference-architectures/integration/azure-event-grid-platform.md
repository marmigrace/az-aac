---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Event Grid platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration; security, networking, management and governance dependencies |
| Owner | Platform service owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; repository context only |

## Business need and boundaries

The [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
identifies Event Grid for discrete events and a file-arrival example. The
recommended platform offers a reusable event-routing capability, not a workload
implementation, stream-processing system or business command broker. Workload
owners define events, handlers and business outcomes; compare
[Service Bus](azure-service-bus-messaging-platform.md) and
[Event Hubs](azure-event-hubs-streaming-platform.md) for other semantics.
The existing estate, baseline, regions, target and service owners are unknown.

### Platform service contract

| Element | Recommended scope and dependency | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Publishers, subscribers and operators; event publishing, delivery and management interfaces. Event schemas and API versions TBD. | Platform and workload owners; agreement missing. |
| Variants and prerequisites | System and custom event sources, topics and subscriptions are candidates; choose source, handler, event schema, identity, network path and destination ownership per use. Namespace versus other resource models and their support must be verified. | Platform, source and handler owners; support unverified. |
| Expectations | Delivery, availability, latency, throughput, retention, support hours, RTO and RPO TBD. | Service owner; no agreement. |
| Boundary | Platform manages shared routing configuration; publishers own event content and handlers own processing, idempotency and destination recovery. External teams supply identity, connectivity, storage and monitoring. | All hand-offs recommended, not accepted. |

## Requirements and traceability

| Source | Provenance and verification |
| --- | --- |
| EG-S01 | Integration selection guide above, repository working tree; establishes scope and validation checks, not approved service targets. |
| EG-S02 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md); repository guardrails apply conditionally. |
| EG-S03 | [Event Grid overview](https://learn.microsoft.com/en-us/azure/event-grid/overview), [delivery and retry](https://learn.microsoft.com/en-us/azure/event-grid/delivery-and-retry), [namespace dead-lettering](https://learn.microsoft.com/en-us/azure/event-grid/dead-letter-event-subscriptions-namespace-topics). Opened and checked 2026-12-08; applicability to the chosen configuration **unverified**. |
| EG-S04 | [Integration patterns](../../patterns/integration/README.md), [domain register](../../capabilities/azure-domain-register.yaml) v1; a [pattern](../../patterns/integration/event-grid-event-distribution.md) exists as guidance, with no Terraform, controls or tests. Working-tree revisions unrecorded. |

The following are recommended design needs, not approved enterprise requirements.

| ID | Need and source | Recommended response / acceptance and evidence |
| --- | --- | --- |
| EG-R01 | Route discrete events with explicit interfaces (S01) | EG-D01; source, schema and subscriber contracts TBD; publish/filter/delivery tests missing. |
| EG-R02 | Protect event flows and identities (S02) | EG-D02; authorised flows, encryption and negative-access tests TBD. |
| EG-R03 | Handle failed delivery and recovery (S01) | EG-D03; retry limits, dead-letter handling and recovery targets TBD; failure exercise missing. |
| EG-R04 | Operate within capacity and cost bounds (S01, S02) | EG-D04; volume, latency, cost and allocation criteria TBD; load and cost tests missing. |
| EG-R05 | Evidence controls and changes (S02, S04) | Deployment and gates below; ownership, control coverage and test records missing. |

IDs in this are local; source-of-truth revisions, cross-artefact model
and acceptance evidence are unverified. Platform owner to agree the criteria.

## Platform architecture and decisions

**Diagram placeholder:** context and logical trust-boundary views, then a
deployment view when placement is known: publishers, Event Grid source/topic
and subscriptions, handlers, dead-letter storage, operators, identity,
network/DNS and monitoring. Show event, management and telemetry directions,
trust transitions, regions and recommended versus external components. Editable
source and render are missing; follow the [diagram standard](../../diagrams/README.md).

Recommended flow: a source publishes to an event route; subscriptions select
events for separately owned handlers; failed deliveries follow a configured
failure path if supported. Operators manage routes separately and monitoring
receives operational signals. For push subscriptions (EG-S03), delivery is
at least once with no order guarantee. Dead-lettering is off by default.
Without it, Event Grid **drops events** that it cannot deliver. Some errors are
never retried, including 400, 413 and 403, and also 401 for webhooks. An
enabled dead-letter store can still lose events: if it is unavailable for four
hours, the event is dropped. Require dead-lettering and an alert on the store's
availability. The retry defaults are 30 delivery attempts and a 1440-minute
event time to live. Private links apply to receiving events only
with pull delivery, not push delivery (EG-S03). Namespace topic behaviour is
separate: do not apply the push defaults to it. Source types and behaviour for
the chosen model and configuration remain **unverified**. No configuration is
represented as implemented.

| Decision | Requirements | Recommendation and trade-off; status |
| --- | --- | --- |
| EG-D01 | R01 | Separate routes and handler contracts by ownership; filtering reduces unwanted deliveries but adds configuration. Choose event schema and model after compatibility review. Recommended. |
| EG-D02 | R02 | Restrict publisher, subscriber and management paths; prefer supported identity and private access per guardrails. Connectivity, identity support and DNS vary by model and are unverified. Recommended. |
| EG-D03 | R03 | Design duplicate-tolerant handlers and a monitored failure path; validate retry, dead-letter storage, expiry, replay and ordering for the chosen resource model. More resilience adds storage and operational effort. Recommended; no delivery guarantee asserted. |
| EG-D04 | R04–R05 | Forecast event and fan-out volumes, monitor delivery failure and cost, and rehearse route changes. Thresholds, price and alerts TBD. Recommended. |

Alternative: choose a different messaging service when command processing or
stream retention is the actual need; selection requires owner review, not
automatic substitution. No service-specific ADR is identified. An
[Event Grid distribution pattern](../../patterns/integration/event-grid-event-distribution.md)
exists as guidance, with no Terraform, controls or tests.
Consequential model, isolation and recovery choices need an owner-led ADR
assessment; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md)
is Recommended, not an accepted network decision.

### Enterprise integration and security

Landing-zone owner supplies placement and policy scopes; identity owner
provides identity lifecycle; network owner provides approved routes and DNS;
monitoring owner provides collection, retention and incident routing. Storage
owner provides any dead-letter destination; handler teams own recovery and
business correctness. Availability, role assignments, connectivity and
hand-offs are unverified. Relevant assets are event payloads, route
configuration and credentials; trust boundaries cross source, service,
handler, storage and management interfaces. Risks include unauthorised
publishing, event leakage and unnoticed delivery failure. Apply EG-D02–D03;
security owner must complete a threat model, access and failure tests and
record residual risk and acceptance. None is evidenced.

## Well-Architected assessment

Platform lens, not certification; EG-S03 was opened and checked 2026-12-08.

| Pillar | Response and trade-off |
| --- | --- |
| Reliability | R03/D03: exercise handler outage and recovery; dead-letter storage and downstream recovery add dependencies. |
| Security | R02/D02: test publisher and management access, encryption and network denials; product feature support unverified. |
| Cost Optimization | R04/D04: review events, fan-out and storage cost; prices and budget unverified. |
| Operational Excellence | R05/D04: monitor delivery failures, route changes and ownership; runbooks and alert routing missing. |
| Performance Efficiency | R04/D04: load-test peak ingress, fan-out and handler capacity; limits and latency targets unverified. |

## Operations, deployment and guardrails

Onboarding: platform agrees source, handler, access and event contract with
consumer owners. Operations: platform monitors routes and failure paths;
handler owners remediate business failures and storage owners support retained
events. Change: version and test schema/filter changes, communicate impact and
rehearse rollback; replay and rollback feasibility are unverified. Exceptions
need scope, risk, compensating controls, approver and review date. Offboarding
requires access removal, route retirement and agreed retention/disposal.
Runbooks, support hours and hand-offs are missing.

| Trace | Pattern / implementation / validation |
| --- | --- |
| R01–R05 | [Pattern](../../patterns/integration/event-grid-event-distribution.md): guidance, with no Terraform, controls or tests. No service-specific deployment root, component version, state/backend owner or test result identified. [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold, not deployment evidence. Engineering owner to supply implementation and tests. |
| R02 / GR-001 | Explicit paths, conditional private access and DNS. Checkov, OPA with unit tests and Azure Policy coverage, assignment and results for this service unverified; network and policy owners to assess and test allowed/denied paths. |
| R02 / GR-002 | Encryption and TLS, identity or approved fallback. Checkov, OPA with unit tests, Azure Policy coverage and live assignment unverified; security and policy owners to test applicable paths. |
| R04–R05 / GR-003 | Required tags on supported resources and allocation for others. Checkov, OPA with unit tests, Azure Policy coverage and assignment unverified; FinOps and policy owners to verify resource support and effective tags. |

## Promotion gates and open items

Recommended gates, subject to repository owner agreement: **design review** by
platform owner for scope and criteria; **architecture approval** separately by
architecture, security and operations for threat model, trade-offs and
exceptions; **deployable** review by engineering, security and operations for
implementation, tests, controls and runbooks. Each decision and dated evidence
is missing. Environment deployment and live control verification require
separate authorisation; approval does not imply deployment.

| Item | Gap and action | Owner / status |
| --- | --- | --- |
| EG-O01 | Agree service contract, targets, region and isolation; absent inputs block selection. | Platform and consumer owners; open. |
| EG-O02 | Verify EG-S03, service-model features, limits and regional availability; request evidence verification. | Evidence verifier via repository owner; open. |
| EG-O03 | Complete threat model, control lifecycle coverage, implementation, tests, recovery and operational acceptance. | Security, engineering and operations; open. |
| EG-O04 | Agree diagram, decision rights, exceptions and source-of-truth revisions. | Repository and platform owners; open. |
