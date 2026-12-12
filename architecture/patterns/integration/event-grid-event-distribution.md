---
type: pattern
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Event distribution with Azure Event Grid

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance only, no Terraform yet; no policy-as-code or tests exist |
| Version | 0.1 |
| Domain | Integration |
| Owner | Integration platform owner (recommended role; not appointed) |
| Last reviewed | 2026-12-08; documentation only |

## Purpose and selection

Route discrete events from publishers to independent subscribers, with
dead-lettering on every subscription. It does not include event schemas,
handlers or business recovery. The
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
covers service choice; platform context is in the
[Event Grid platform reference architecture](../../reference-architectures/integration/azure-event-grid-platform.md).

Choose the delivery model first. It decides the network design.

| Question | Push (basic tier) | Pull (namespace topic) |
| --- | --- | --- |
| Who starts delivery | Event Grid calls the destination | Consumer reads and settles events |
| Private endpoint for delivery | [Not supported](https://learn.microsoft.com/azure/event-grid/consume-private-endpoints) | Supported |
| Azure system and partner events | [Supported](https://learn.microsoft.com/azure/event-grid/choose-right-tier) | Not supported |

Namespaces also offer [push to Event Hubs](https://learn.microsoft.com/azure/event-grid/choose-right-tier);
that delivery cannot use a private endpoint either.

| Requirement and source | Recommended decision | Alternative or trade-off |
| --- | --- | --- |
| Private consumption, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Pull delivery with a namespace private endpoint | If push is needed, record a GR-001 exception for the public delivery path. |
| Undeliverable events are kept | [Configure dead-lettering](https://learn.microsoft.com/azure/event-grid/delivery-and-retry); it is off by default | Needs a storage account, access and a replay owner. |
| Identity, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Managed identity for [delivery](https://learn.microsoft.com/azure/event-grid/managed-service-identity) and dead-lettering where supported | Webhook authentication needs separate design. |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Require its four tag keys on taggable resources | Operators supply approved values. |

### When to use

Use it where publishers announce state changes and each subscriber handles
them independently, and handlers tolerate repeats.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| Ordered processing | [Event Grid does not guarantee order](https://learn.microsoft.com/azure/event-grid/delivery-and-retry) | Assess Service Bus |
| High-volume time-ordered stream with replay | Not a stream log | [Private event streaming](private-event-hubs.md) |
| Push delivery where traffic must stay in private address space | [Push cannot use private endpoints](https://learn.microsoft.com/azure/event-grid/consume-private-endpoints) | Pull delivery |
| Azure system events that must be consumed only privately | Namespace topics cannot receive them | Push to a service that the consumer reads privately, with a recorded exception |

### Use cases

Illustrative, none tested:

- A storage event starts file processing (push).
- A private application reads its own domain events at its own pace (pull).

## Logical diagram

**Event distribution with Azure Event Grid, logical view.** Maturity: guidance; not deployed. Version 0.1,
2026-12-08; owner as above. [Source](../../diagrams/event-grid-event-distribution-logical.mmd).

```mermaid
flowchart LR
  publisher["External: publisher"]
  identity["External: managed identities and role assignments"]
  subgraph push["Variant A: push, Event Grid basic"]
    topic["Not in code: custom topic and event subscription"]
  end
  subgraph pull["Variant B: pull, Event Grid namespace"]
    nstopic["Not in code: namespace topic and queue subscription"]
  end
  handler["External: push destination, reached by public endpoint"]
  consumer["External: pull consumer in a private network"]
  dead["External: Blob Storage dead-letter container"]
  publisher -->|"publish"| topic
  publisher -->|"publish CloudEvents"| nstopic
  topic -->|"push, not over a private endpoint"| handler
  consumer -->|"receive and settle, private endpoint"| nstopic
  topic -->|"dead-letter"| dead
  nstopic -->|"dead-letter"| dead
  topic -.->|"use identity"| identity
  nstopic -.->|"use identity"| identity
  classDef notincode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class topic,nstopic notincode
  class publisher,identity,handler,consumer,dead external
```

Legend: "Not in code" is within the recommended component and is not in source.
"External" is supplied by someone else. Subgraphs mark trust boundaries.

Text description: in variant A, a publisher sends events to a custom topic, which
pushes them to a destination over a public endpoint. In variant B, a publisher
sends CloudEvents to a namespace topic and a private consumer pulls and settles
them. Both dead-letter to external Blob Storage.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Topic | Custom or system topic (A); namespace topic (B) | Receives events | Required | Integration platform |
| Subscription | Push or queue event subscription | Filters and delivers | Required | Integration platform and consumer |
| Dead-letter store | Blob Storage container | Keeps undelivered events | Required by this pattern | Data or platform owner |
| Private endpoint | Namespace (B); custom topic or domain ingress (A) | Private publish or consume path | Required where GR-001 applies | Network owner |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| Publisher | Topic | Publish | HTTPS; identity method to be designed |
| Event Grid | Push destination | Deliver (A) | HTTPS or AMQP by destination; managed identity where supported |
| Consumer | Namespace topic | Receive, acknowledge, release or reject (B) | HTTPS; identity method to be designed |
| Event Grid | Blob Storage | Dead-letter | Managed identity with Storage Blob Data Contributor |

## Assumptions, dependencies and constraints

Private endpoints on [custom topics and domains](https://learn.microsoft.com/azure/event-grid/configure-private-endpoints)
cover publishing into them only. System topics do not support private
endpoints. A common secure option for push is a
[managed identity to Event Hubs, Service Bus or Storage](https://learn.microsoft.com/azure/event-grid/managed-service-identity),
which the consumer then reads over a private link. The first hop still uses
public address space.

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Push destination | Workload owner | Reachable from Event Grid; handles duplicates and out-of-order events. |
| Dead-letter storage account and container | Data owner | Verify identity, firewall settings and that writes succeed. |
| Private endpoint and DNS | Network owner | Test publish and pull paths separately. |
| Replay process | Workload owner | Nothing replays dead-lettered events for you. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Guidance only, no Terraform yet |
| Terraform component | Gap; no Event Grid module exists |
| Version or revision | Gap: no code |
| Preconfigured baseline | Recommended, not in code: dead-lettering on, managed identity, public network access disabled where the resource supports it, GR-003 tags |

### Deployment entrypoint

Gap for every field: root configuration or deployment mechanism, prerequisites, state and migration, deployment steps
and verification evidence. Nothing has been run. Parameter types, defaults and
validation below are not designed.

| Parameter | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| Name, location, resource group, tags | Required | Not designed | Placement and cost allocation |
| Delivery model | Required | Push or pull | Network and source need |
| Dead-letter container and identity | Required | Blob Storage | Retain undelivered events |
| Retry settings | No value chosen | Service limits by model | Handler recovery time |
| Event filters and schema | Required | CloudEvents 1.0 preferred; namespace topics require it | Consumer contract |

No outputs exist in code. A change to the baseline above needs architecture review.

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| A: basic push | Azure or partner events; handlers that accept push | Zone and region behaviour not assessed; unverified | Guidance only, no Terraform yet |
| B: namespace pull | Private consumption of application events | Zone and region behaviour not assessed; unverified | Guidance only, no Terraform yet |
| Namespace push to Event Hubs | Stream onward from namespace topics | Unverified | Not designed |
| MQTT broker | Device messaging | Unverified | Out of scope |

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | Delivery is [at least once](https://learn.microsoft.com/azure/event-grid/delivery-and-retry). See dead-letter behaviour below. |
| Security | Push has a public delivery path. Validate webhook callers. |
| Cost Optimization | Tier, operations, private endpoints and dead-letter storage add cost. |
| Operational Excellence | Alert on delivery failures, dropped events and dead-letter growth; not designed. |
| Performance Efficiency | Tiers differ in throughput and retention limits; [check them](https://learn.microsoft.com/azure/event-grid/choose-right-tier). |
| Identity | Delivery, dead-letter, publish and consume permissions are separate. |
| Network | Publishing and delivery are separate paths; secure each. |
| Data | Dead-lettered events contain payloads; apply classification and retention. |
| Operations | Handlers must be idempotent. |

## Requirement inheritance

Apply the [Event Grid standard](../../standards/event-grid.md) to Basic push
and namespace pull subscriptions. A failed dead-letter write can lose an event.
Test that path before connecting a publisher. Use the
[Blob Storage standard](../../standards/blob-storage.md) for the dead-letter
store and the [private connectivity standard](../../standards/private-connectivity.md)
for private endpoints.

The table assigns work to the design and operating teams. The
[guardrail register](../../standards/all-resources/coverage.yaml) records
automated checks. No Event Grid implementation or runtime test exists here.

| ID | Disposition | Responsibility and evidence to collect |
| --- | --- | --- |
| EG-STD-001 | Inherited | For Basic push, the platform team forces a permanent test failure on each subscription and locates the event in protected storage. |
| EG-STD-002 | Inherited | For namespace pull, reject a test event and verify its arrival in the configured Blob container using the assigned writer identity. |
| EG-STD-003 | Inherited | Test private name resolution and client connections for supported publishers and pull consumers. Record any GR-001 exception. |
| EG-STD-004 | Inherited | Disable public access where supported and repeat the client test from an untrusted network. Check any exception against GR-001. |
| EG-STD-005 | Inherited | Before enabling push, the network owner obtains a GR-001 exception covering the destination, caller controls, approver and review date. |
| EG-STD-006 | Inherited | For supported destinations, grant the managed identity only the send or storage permissions its operation needs. Test each grant separately. |
| EG-STD-007 | Inherited | For a webhook, the consumer authenticates each delivery and rejects an unauthorised sender before processing. |
| EG-STD-008 | Inherited | Test every connection for Transport Layer Security (TLS) 1.2 or later, including deliveries and dead-letter writes. |
| EG-STD-009 | Inherited | Before activation, send an event twice and verify one committed business outcome. |
| EG-STD-010 | Inherited | The pull consumer acknowledges only after commit. Interrupt processing before commit and verify redelivery after lock expiry. |
| EG-STD-011 | Inherited | Where zone survival is required, verify regional support and the failure behaviour of the topic, handler and dead-letter store. |
| EG-STD-012 | Inherited | The replay owner restores one failed event within the agreed recovery target and checks for duplicate effects. |
| EG-STD-013 | Inherited | Simulate delivery and storage failures separately. Confirm the responder receives each alert before the corresponding retry window closes. |
| EG-STD-014 | Inherited | For client publishing, trace a denied test publication through to a security alert. |
| EG-STD-015 | Inherited | The data owner compares payload ages and the storage lifecycle rule with the approved retention period. |
| EG-STD-016 | Inherited | Before routing changes, check that the intended subscriber receives matching events and no excluded events. |
| EG-STD-017 | Inherited | Exercise all subscribers at the expected peak rate and compare delivery lag with the agreed latency target. |
| EG-STD-018 | Inherited | At creation, check each taggable resource against the four GR-003 keys and approved values. |
| EG-STD-019 | Inherited | Estimate each subscriber's share of traffic, retries, private endpoints and storage. Record the reason for any alternative allocation. |
| EG-STD-020 | Inherited | For direct application access, test the assigned publish or receive operation. Verify the same client cannot use an unassigned operation or topic. |

## Guardrail lifecycle mapping

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md): private publish and pull; push exception | Missing | Policy and tests missing | No definition or assignment | Gap; network and policy owners |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encrypted transport and managed identity | Missing | Policy and tests missing | No definition or assignment | Gap; security and policy owners |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): four required tags | Missing | Policy and tests missing | No definition or assignment | Gap; governance and policy owners |

No check runs at any stage. Runtime compliance, drift monitoring and exception
handling are not set up; follow each guardrail's exception rules.

## Tests and validation

| Requirement or control | Recommended test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Dead-lettering | Force a permanent failure and an expiry; the event appears in the container | Not run | Integration platform |
| Dead-letter store unavailable | Alert fires before events are dropped | Not run | Operations owner |
| Private pull | Pull works privately; public access fails | Not run | Network owner |
| Duplicates and order | Handler gives one business outcome | Not run | Workload owner |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | Gap; no controls | Policy engineer |

## Operations

**Dead-lettering differs by model.**

- Basic push: Event Grid [retries on a schedule](https://learn.microsoft.com/azure/event-grid/delivery-and-retry);
  defaults are 30 attempts and 1,440 minutes. Some errors are not retried. If
  the dead-letter location is unavailable for four hours, the event is dropped.
- Namespace topics: [Blob Storage is the only dead-letter destination](https://learn.microsoft.com/azure/event-grid/dead-letter-event-subscriptions-namespace-topics).
  Rejected events are dead-lettered. If the blob write keeps failing past the
  maximum retry period (configurable, up to two days), the event is dropped.

Name an owner to review, replay and purge dead-lettered events.
No runbook exists (gap).

## Known limitations

- No component, entrypoint, controls or tests.
- Push delivery cannot meet a private-only path.
- Namespace topics cannot take Azure system or partner events.
- Publisher and consumer authentication, and dead-letter storage network
  restrictions, are not designed or verified.

## Related artefacts and sources

- [Event Grid platform reference architecture](../../reference-architectures/integration/azure-event-grid-platform.md)
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
- Microsoft Learn, opened 2026-12-08 and not verified in a deployment:
  [Choose an Event Grid tier](https://learn.microsoft.com/azure/event-grid/choose-right-tier),
  [Delivery over private link](https://learn.microsoft.com/azure/event-grid/consume-private-endpoints),
  [Pull delivery](https://learn.microsoft.com/azure/event-grid/pull-delivery-overview),
  [Private endpoints for topics and domains](https://learn.microsoft.com/azure/event-grid/configure-private-endpoints),
  [Delivery and retry](https://learn.microsoft.com/azure/event-grid/delivery-and-retry),
  [Namespace dead-lettering](https://learn.microsoft.com/azure/event-grid/dead-letter-event-subscriptions-namespace-topics),
  [Delivery with managed identity](https://learn.microsoft.com/azure/event-grid/managed-service-identity).
