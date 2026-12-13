---
type: reference-architecture
maturity: guidance
sources_checked: null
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
| Last reviewed | 2026-12-08; repository context and Microsoft Learn pages, nothing tested in Azure |

## Business need and boundaries

Azure Event Grid is a managed publish-subscribe service. A **publisher** sends an
**event**, a notice that something happened, to a **topic**. Each **event
subscription** on the topic selects events and makes them available to a
**handler**, the subscriber that acts on them. Sending one event to several
subscriptions is called **fan-out**.

Use this document if you run or adopt a shared platform for routing **discrete
events**. A discrete event reports one state change that a handler can react to
on its own. The
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
gives a file landing in Blob Storage and starting processing as an example.

| Need | Service |
| --- | --- |
| React to a discrete event, such as a file arriving | Event Grid |
| A business command that a receiver must act on, or ordered processing | Assess [Service Bus](azure-service-bus-messaging-platform.md), not Event Grid |
| A time-ordered stream that consumers replay, such as telemetry | Assess [Event Hubs](azure-event-hubs-streaming-platform.md), not Event Grid |

The recommended platform offers a reusable event-routing capability. It is not a
workload implementation, stream-processing system or business command broker.
Event Grid also has an MQTT broker for device messaging (MQTT is a lightweight
publish-subscribe protocol). The MQTT broker is **out of scope** here.

Workload owners define events, handlers and business outcomes. The existing
estate, baseline, regions, target and service owners are unknown.

### Start here

The [namespace/topic module](../../../infra/terraform/modules/integration/event-grid/README.md) and [example](../../../infra/terraform/examples/event-grid/README.md) have mock plan tests.
The [runbook](../../runbooks/event-grid-operations.md) is guidance without Azure rehearsal.
The component excludes queue subscriptions, dead-letter storage, handlers and publish grants.
Network owners supply the private endpoint and DNS. Service-specific policy controls and live evidence remain absent.

1. Check the table above. Continue only if your need is discrete events.
2. Collect the inputs below. You are ready when each has a value and a named
   person.

   | Input | Ask |
   | --- | --- |
   | Event source, schema (the shape of an event), volume and handlers | Source and handler owners |
   | Targets, region and isolation needs | Platform and consumer owners |
   | Network path, private DNS (name resolution) and identity | Network and identity owners |
   | Storage account for undeliverable events, and its retention | Storage owner |

3. [Choose the delivery model](#platform-architecture-and-decisions). It decides
   the network design.
4. Follow the
   [event distribution pattern](../../patterns/integration/event-grid-event-distribution.md).
   It is guidance with a narrow namespace/topic component.
5. Apply the event loss checklist below.
6. Run the [minimum checks](#requirements-and-traceability) and keep the results.
7. Take the results to the [promotion gates](#promotion-gates-and-open-items).

### Platform service contract

| Element | Recommended scope and dependency | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Publishers, subscribers and operators; event publishing, delivery and management interfaces. Event schemas and API versions TBD. | Platform and workload owners; agreement missing. |
| Variants and prerequisites | System and custom event sources, topics and subscriptions are candidates. Choose source, handler, event schema, identity, network path and destination ownership per use. Support for your chosen resource model must be verified. | Platform, source and handler owners; support unverified. |
| Expectations | Delivery, availability, latency, throughput, retention, support hours, recovery time objective (RTO) and recovery point objective (RPO) TBD. | Service owner; no agreement. |
| Boundary | Platform manages shared routing configuration; publishers own event content and handlers own processing, idempotency (a repeated event causes no extra effect) and destination recovery. External teams supply identity, connectivity, storage and monitoring. | All hand-offs recommended, not accepted. |

## Requirements and traceability

| Source | Provenance and verification |
| --- | --- |
| EG-S01 | Integration selection guide above, repository working tree; establishes scope and validation checks, not approved service targets. |
| EG-S02 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) apply conditionally. See the [Event Grid standard](../../standards/event-grid.md) for subscription requirements. |
| EG-S03 | [Event Grid overview](https://learn.microsoft.com/en-us/azure/event-grid/overview), [choose a tier](https://learn.microsoft.com/en-us/azure/event-grid/choose-right-tier), [pull delivery](https://learn.microsoft.com/en-us/azure/event-grid/pull-delivery-overview), [delivery and retry](https://learn.microsoft.com/en-us/azure/event-grid/delivery-and-retry), [namespace dead-lettering](https://learn.microsoft.com/en-us/azure/event-grid/dead-letter-event-subscriptions-namespace-topics), [delivery over private link](https://learn.microsoft.com/en-us/azure/event-grid/consume-private-endpoints), [private endpoints for topics and domains](https://learn.microsoft.com/en-us/azure/event-grid/configure-private-endpoints), [private endpoints for namespaces](https://learn.microsoft.com/en-us/azure/event-grid/configure-private-endpoints-pull), [delivery with managed identity](https://learn.microsoft.com/en-us/azure/event-grid/managed-service-identity), [delivery authentication](https://learn.microsoft.com/en-us/azure/event-grid/security-authentication). Opened and checked 2026-12-08; applicability to the chosen configuration **unverified**. |
| EG-S04 | [Integration patterns](../../patterns/integration/README.md); a [pattern](../../patterns/integration/event-grid-event-distribution.md) exists as guidance, with namespace/topic Terraform and mock tests. Full delivery and service-specific policy controls remain open. Working-tree revisions unrecorded. |

The following are recommended design needs, not approved enterprise requirements.

| ID | Need and source | Recommended response / acceptance and evidence |
| --- | --- | --- |
| EG-R01 | Route discrete events with explicit interfaces (EG-S01) | EG-D01; source, schema and subscriber contracts TBD; publish/filter/delivery tests missing. |
| EG-R02 | Protect event flows and identities (EG-S02) | EG-D02; authorised flows, encryption and negative-access tests TBD. |
| EG-R03 | Handle failed delivery and recovery (EG-S01) | EG-D03; retry limits, dead-letter handling and recovery targets TBD; failure exercise missing. |
| EG-R04 | Operate within capacity and cost bounds (EG-S01, EG-S02) | EG-D04; volume, latency, cost and allocation criteria TBD; load and cost tests missing. |
| EG-R05 | Evidence controls and changes (EG-S02, EG-S04) | Deployment and gates below; ownership, control coverage and test records missing. |

IDs in this document are local. Source-of-truth revisions, cross-artefact model
and acceptance evidence are unverified. The platform owner is to agree the
criteria.

**Minimum checks.** These are recommended and none has been run. They do not
replace the acceptance criteria above.

| Check | Expected result |
| --- | --- |
| Publish an event that matches a subscription filter | It reaches the handler |
| Publish an event that does not match the filter | The handler does not receive it |
| Force a permanent delivery failure, and separately let an event expire | Each event appears in the dead-letter container |
| For namespace pull, let one event lock expire after saving the business change | The event can be received again. The second attempt detects the saved change and acknowledges without repeating it. |
| Make the dead-letter store unavailable in a test environment | An alert fires before events are dropped |
| Publish with an unauthorised identity | The publish is refused |
| With private pull, pull privately and then over the public path | The private pull works and public access fails |
| Deliver the same event twice, and deliver events out of order | The handler gives one correct business outcome |

## Platform architecture and decisions

The logical view separates publisher, service, consumer and operator responsibilities. It shows Basic push and namespace pull as alternative examples. Namespace push destinations are outside this view, not excluded by the service.
Placement and regions remain adopter inputs. The platform architect owns this proposed view, version 0.3, 13 December 2026.
[Editable Mermaid source](../../diagrams/azure-event-grid-platform-trust.mmd) and [standalone SVG](../../diagrams/azure-event-grid-platform-trust.svg). Solid arrows show data operations. Dashed arrows show administration and telemetry.

```mermaid
flowchart TB
  accTitle: Event Grid delivery and operator boundaries
  accDescr: Alternative Basic push and namespace queue pull examples. Publishers, push endpoints, pull consumers and replay identities are distinct. Dead-letter storage is conditional and separately protected.
  pub["External: publisher identity"]
  subgraph basic["Example variant: Basic push"]
    topic["Basic topic and subscription"]
  end
  subgraph namespace["Example variant: namespace pull"]
    queue["Namespace topic and queue subscription"]
  end
  handler["External: push handler endpoint"]
  consumer["External: pull consumer identity"]
  store["External: protected Blob dead-letter storage"]
  replay["External: replay identity"]
  ops["External: platform operator"]
  monitor["External: monitoring owner"]
  pub -->|"Authorised publication to chosen variant"| topic
  pub -->|"Authorised publication to chosen variant"| queue
  topic -->|"Push over approved delivery path"| handler
  consumer -->|"Receive, acknowledge, release or reject"| queue
  topic -->|"Undeliverable events if configured"| store
  queue -->|"Expired or rejected events if configured"| store
  replay -->|"Read authorised retained events"| store
  replay -->|"Republish reviewed events to chosen variant"| topic
  replay -->|"Republish reviewed events to chosen variant"| queue
  ops -.->|"Manage routes and permissions"| topic
  ops -.->|"Manage routes and permissions"| queue
  ops -.->|"Manage replay permissions"| store
  topic -.->|"Delivery and security signals"| monitor
  queue -.->|"Delivery and security signals"| monitor
  store -.->|"Write failures and retention"| monitor
```

Network owners provide the supported private path and DNS.
For push, the approved public-path exception remains required.
Unauthorised publication stops at the service boundary.
Storage owners govern dead-letter access and retention separately from handlers.
The replay owner reads retained events under separate grants and republishes them.
The handler must tolerate duplicates. Monitoring does not establish successful business processing.

Recommended flow:

1. A source publishes to an event route (a topic and its subscriptions).
2. Subscriptions select events for separately owned handlers.
3. Failed deliveries follow a configured failure path, if supported.
4. Operators manage routes separately. Monitoring receives operational signals.

No configuration is represented as implemented.

### Choose the delivery model

With **push delivery**, Event Grid sends events to the handler. With **pull
delivery**, the handler connects to Event Grid and reads them. Pull delivery
exists only on **namespaces**, the Event Grid resource that holds namespace
topics. Microsoft calls namespaces the standard tier. Custom, system, domain and
partner topics form the basic tier, which delivers by push.

| Question | Push, basic tier | Pull, namespace topic |
| --- | --- | --- |
| Choose it when | You need Azure system or partner events, or handlers that accept push | A consumer must receive privately or control when it reads |
| Event sources | Custom application, Azure system and partner events | Your own application events only, in CloudEvents 1.0 (an open event format) |
| Azure system events, including the Blob Storage file example | Supported | **Not supported** |
| Receive over a private endpoint | **Not supported** | Supported |
| Maximum retention | 1 day | 7 days |
| Dead-lettering | See the push behaviour below | Blob Storage only. See the namespace behaviour below |

Namespace topics can also push, for example to Event Hubs. That push cannot use
a private endpoint either. Microsoft pages differ on which other destinations
namespace push supports, so treat those as **unverified**.

Recommended: use pull where the consumer must receive privately and the events
are your own. Otherwise use push where its sources and handlers fit. Source types
and behaviour for the chosen model and configuration remain **unverified**.

### Network paths

Publishing and delivery are separate paths. Secure each one.

- A consumer can receive over a private endpoint only with pull delivery.
  Push delivery cannot use a private endpoint.
- Custom topics and domains accept private endpoints for publishing into them
  only. A client in a private network can publish to, or pull from, a namespace
  through its private endpoint.
- System topics do not support private endpoints.
- Disable public network access where the resource supports it.
- Private endpoints are not supported on dual-stack (IPv4 and IPv6) namespaces
  while dual stack is in **preview**.

If you need push, record a [GR-001](../../standards/all-resources/GR-001-network-isolation.md)
exception for the public delivery path. Include compensating controls and a
review or expiry date. Use managed identity (an Azure-managed credential) for
delivery where the destination supports it.

One option is to push from a custom topic or domain, with managed identity, to
Event Hubs, Service Bus or Storage. The consumer then reads over a private link.
The first hop still uses public address space.

### Prevent event loss

**Dead-lettering** saves undeliverable events to a Blob Storage container. For
push subscriptions on custom, system, domain and partner topics, it is off by
default. Without it, Event Grid **drops events** that it cannot deliver.

For those push subscriptions:

- Delivery is at least once with no order guarantee.
- Some errors are never retried, including 400, 413 and 403, and also 401 for
  webhooks.
- The retry defaults are 30 delivery attempts and a 1440-minute event time to
  live.
- An enabled dead-letter store can still lose events. If it is unavailable for
  four hours, the event is dropped.
- Dead-lettered events are also dropped if the dead-letter destination is not
  found.

For a namespace pull subscription, receiving an event gives the consumer a
lock token. Acknowledge that token after saving the business change.
Acknowledging removes this subscription's copy. Other subscriptions keep
their copies. Release an event for another attempt, or reject it when
processing cannot succeed. If the lock expires before acknowledgement,
another consumer can receive the event. Make processing safe to repeat.
[Namespace pull delivery](https://learn.microsoft.com/en-us/azure/event-grid/pull-delivery-overview).

- Rejected events are dropped if no dead-letter destination is available.
- If the blob write still fails after the maximum retry period, the event is
  **dropped**. The period is configurable, up to two days.

| Action, on every subscription | Owner (recommended) | Test |
| --- | --- | --- |
| Enable dead-lettering | Platform owner, with storage owner | A forced failure appears in the container |
| Alert on the store's availability, and on deletion or change of the container | Operations and storage owners | The alert fires before events are dropped |
| Handle errors that are never retried | Handler owner | A rejected request is dead-lettered and investigated |
| Set retry limits and time to live to cover handler recovery time | Platform and handler owners | An expired event is dead-lettered |
| Alert on delivery failures, dropped events and dead-letter growth | Operations owner | Each alert reaches the named responder |
| Name a role to review, replay and purge dead-lettered events | Platform owner names it, workload owner recommended | A test event is replayed, then purged |

Nothing replays dead-lettered events for you. No alert thresholds are agreed.

### Decisions

| Decision | Requirements | Recommendation and trade-off; status |
| --- | --- | --- |
| EG-D01 | EG-R01 | Separate routes and handler contracts by ownership. Filtering reduces unwanted deliveries but adds configuration. Choose push or pull with the table above, and the event schema after compatibility review. Recommended. |
| EG-D02 | EG-R02 | Restrict publisher, subscriber and management paths. Prefer supported identity and private access per guardrails. Push needs a recorded GR-001 exception. Identity support and DNS vary by model and are unverified. Recommended. |
| EG-D03 | EG-R03 | Design duplicate-tolerant handlers and a monitored failure path. Validate retry, dead-letter storage, expiry, replay and ordering for the chosen resource model. More resilience adds storage and operational effort. Recommended; no delivery guarantee asserted. |
| EG-D04 | EG-R04, EG-R05 | Forecast event and fan-out volumes, monitor delivery failure and cost, and rehearse route changes. Thresholds, price and alerts TBD. Recommended. |

Alternative: choose a different messaging service when command processing or
stream retention is the actual need. Selection requires owner review, not
automatic substitution. No service-specific architecture decision record (ADR)
is identified. An
[Event Grid distribution pattern](../../patterns/integration/event-grid-event-distribution.md)
exists as guidance, with namespace/topic Terraform and mock tests. Full delivery and service-specific policy controls remain open. Consequential model,
isolation and recovery choices need an owner-led ADR assessment.
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended, not an accepted network decision.

### Enterprise integration and security

Other teams supply these. Availability, role assignments, connectivity and
hand-offs are unverified.

| Supplier | Provides |
| --- | --- |
| Landing-zone owner | Placement and policy scopes |
| Identity owner | Identity lifecycle |
| Network owner | Approved routes and DNS |
| Monitoring owner | Collection, retention and incident routing |
| Storage owner | Any dead-letter destination |
| Handler teams | Recovery and business correctness |

Recommended controls, none of them verified:

- Grant publish, delivery, dead-letter, consume and management permissions
  separately.
- Authenticate webhook callers. Microsoft documents Microsoft Entra ID tokens or
  a client secret in a query parameter. Protect and rotate any secret.
- Use managed identity for delivery and dead-lettering where supported. For
  namespace dead-lettering, the identity needs Storage Blob Data Contributor on
  the storage account.
- Restrict network access to the dead-letter storage account, and test that
  writes still succeed.
- Dead-lettered events contain payloads. Classify them, and have the storage
  owner own their retention.

Relevant assets are event payloads, route configuration and credentials. Trust
boundaries cross source, service, handler, storage and management interfaces.
Risks include unauthorised publishing, event leakage and unnoticed delivery
failure. Apply EG-D02 and EG-D03. The security owner must complete a threat
model, access and failure tests, and record residual risk and acceptance. None is
evidenced.

## Well-Architected assessment

Platform lens, not certification. EG-S03 was opened and checked 2026-12-08.

| Pillar | Response and trade-off |
| --- | --- |
| Reliability | EG-R03, EG-D03: exercise handler outage and recovery; dead-letter storage and downstream recovery add dependencies. |
| Security | EG-R02, EG-D02: test publisher and management access, encryption and network denials; product feature support unverified. |
| Cost Optimization | EG-R04, EG-D04: review tier or delivery model, events, fan-out, private endpoints and dead-letter storage cost; prices and budget unverified. |
| Operational Excellence | EG-R05, EG-D04: monitor delivery failures, route changes and ownership; the [runbook](../../runbooks/event-grid-operations.md) is untested and alert routing remains open. |
| Performance Efficiency | EG-R04, EG-D04: load-test peak ingress, fan-out and handler capacity; limits and latency targets unverified. |

## Operations, deployment and guardrails

| Activity | What happens |
| --- | --- |
| Onboarding | Platform agrees source, handler, access and event contract with consumer owners. |
| Operations | Platform monitors routes and failure paths, including dropped events and dead-letter growth. Handler owners remediate business failures. Storage owners support retained events. The named role replays and purges dead-lettered events. |
| Change | Version and test schema/filter changes, communicate impact and rehearse rollback. Replay and rollback feasibility are unverified. |
| Exceptions | Record scope, risk, compensating controls, approver and review date. |
| Offboarding | Remove access, retire routes and apply agreed retention and disposal. |

The [runbook](../../runbooks/event-grid-operations.md) is untested. Support hours and hand-offs remain open.

The repository has **no** Checkov check, OPA policy, unit test or Azure Policy
definition for Event Grid. No control checks these guardrails. Live Azure Policy
assignment in any environment is unverified.

| Trace | Pattern / implementation / validation |
| --- | --- |
| EG-R01 to EG-R05 | [Pattern](../../patterns/integration/event-grid-event-distribution.md): guidance, with namespace/topic Terraform and mock tests. Full delivery and service-specific policy controls remain open. The [example](../../../infra/terraform/examples/event-grid/README.md) supplies a namespace/topic root. State ownership and live delivery evidence remain open. [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking. It does not demonstrate service deployment. Engineering owner to supply implementation and tests. |
| EG-R02 / GR-001 | Explicit paths, conditional private access and DNS. Controls missing, live assignment unverified. Network and policy owners to assess and test allowed and denied paths. |
| EG-R02 / GR-002 | Encryption and Transport Layer Security (TLS), identity or approved fallback. Controls missing, live assignment unverified. Security and policy owners to test applicable paths. |
| EG-R04, EG-R05 / GR-003 | Required tags on supported resources and allocation for others. Controls missing, live assignment unverified. FinOps (cloud cost management) and policy owners to verify resource support and effective tags. |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify publisher and handler identities, delivery grants and webhook secrets. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify delivery alerts, dead-letter replay and protected payload copies. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify resource-model support, reviewed filters and subscription drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Promotion gates and open items

Recommended gates, subject to repository owner agreement:

| Gate | Who reviews | What |
| --- | --- | --- |
| **Design review** | Platform owner | Scope and criteria |
| **Architecture approval** | Architecture, security and operations, separately | Threat model, trade-offs and exceptions |
| **Deployable** review | Engineering, security and operations | Implementation, tests, controls and runbooks |

Each decision and dated evidence is missing. Environment deployment and live
control verification require separate authorisation. Approval does not imply
deployment.

| Item | Gap and action | Owner / status |
| --- | --- | --- |
| EG-O01 | Agree service contract, targets, region and isolation; absent inputs block selection. | Platform and consumer owners; open. |
| EG-O02 | Verify EG-S03, service-model features, limits and regional availability; request evidence verification. | Evidence verifier via repository owner; open. |
| EG-O03 | Complete threat model, control lifecycle coverage, implementation, tests, recovery and operational acceptance. | Security, engineering and operations; open. |
| EG-O04 | Agree diagram, decision rights, exceptions and source-of-truth revisions. | Repository and platform owners; open. |
