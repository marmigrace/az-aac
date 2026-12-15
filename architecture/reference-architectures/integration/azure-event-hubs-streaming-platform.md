---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Event Hubs streaming platform

This is guidance for a shared Azure Event Hubs service. Event Hubs takes in a
stream of events that several applications can read independently.
The [11 December test](../../../infra/tests/azure/event-hubs/evidence-2026-12-11.md)
caught a change to authentication on a Standard namespace. It sent no events.
Throughput, client recovery and regional failover still need testing.

- **Use it** if you run, or plan to run, event streaming as a shared platform for
  several teams. For commands or work items handled one message at a time,
  assess [Service Bus](azure-service-bus-messaging-platform.md) instead.
- **Decide** the [tier and partition counts](#tier-and-partition-choices),
  shared or separate namespaces, retention and regional recovery. Some of these
  are hard or impossible to reverse.
- **Next**, follow [Start here](#start-here).

The settings each namespace should meet are in the
[Event Hubs resource standard](../../standards/event-hubs.md). The build is
described in the
[private Event Hubs pattern](../../patterns/integration/private-event-hubs.md).

Terms used in this document:

| Term | Meaning |
| --- | --- |
| Namespace | The container for event hubs. Network, identity and capacity settings apply to it. |
| Event hub | One stream of events inside a namespace. |
| Partition | One ordered sequence of events within an event hub. |
| Consumer group | One independent view of an event hub, with its own read position. |
| Checkpoint | The read position a consumer saves so it can resume. |
| TU, PU, CU | Units of purchased capacity: throughput unit (Standard), processing unit (Premium) and capacity unit (Dedicated). |
| AMQP | Advanced Message Queuing Protocol, which the Azure SDKs use. |
| SAS | Shared access signature, a key-based way to authorise clients. |

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. The pattern is buildable, with a service module and tests. One Azure test kit run is recorded. No service approval |
| Version | 0.3 |
| Domain | Integration, with networking, security, governance and management dependencies |
| Owner | Platform service owner recommended. Appointment unverified |
| Last reviewed | 2026-12-09, repository context. Selected recovery and quota guidance checked on 12 December 2026 |

## Start here

A Terraform [service module](../../../infra/terraform/modules/integration/event-hubs/README.md)
and a [single-service root](../../../infra/terraform/examples/event-hubs/README.md)
exist. These steps take you
to a reviewed plan, not to a production service.

1. Collect the inputs in the pattern's
   [What you supply](../../patterns/integration/private-event-hubs.md#what-you-supply)
   table. It lists every variable, including the lock, auto-inflate maximum,
   trusted services bypass and telemetry. The roles are recommended, not
   assigned. From this design, add the tier and capacity from consumer rates
   (platform owner) and the event hubs from the workload owners.

2. Make the [tier and partition choices](#tier-and-partition-choices). Check
   that the [module limits](#pattern-selection) do not rule you out.
3. In `infra/terraform/examples/event-hubs/`, run the local checks. It worked if
   all three pass. They use mock providers and do not contact Azure.

   ```sh
   terraform init -backend=false
   terraform validate
   terraform test
   ```

4. Configure an approved remote backend, then initialise and plan. Never commit
   state, plans or real IDs. It worked if the plan creates the namespace, your
   event hubs and added consumer groups, the private endpoint and the lock
   (EH-STD-009). Reject any
   plan that replaces or destroys a namespace or event hub (EH-STD-011).
5. Run the [Event Hubs policy checks](../../../infra/policy-as-code/EventHubs.md)
   on the plan. They are partial. Confirm the expected resources are in the
   plan, because a plan with no matching resource also passes.
6. Stop here. Deployment needs a separate authorisation under the
   [promotion gates](#promotion-gates-and-acceptance), and deployment steps are
   not yet written.

After an authorised non-production deployment, add what the module does not
create, then test it:

1. The monitoring owner creates a diagnostic setting (EH-STD-006). Resource logs are
   [not collected until one exists](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings)
   ([EH-S13](#requirements-and-traceability)). It worked if records reach the destination. Microsoft says data
   should start within 90 minutes.
2. The identity and security owner assigns data roles to producers and consumers.
3. The monitoring owner creates alerts for throttling and consumer lag
   (EH-STD-010). The [runbook](../../runbooks/event-hubs.md) lists the signals
   and their gaps. No authentication failure signal is verified, so no alert for
   it is required. Thresholds are your input.
4. From an approved network, check that the namespace name resolves to a private
   address, and that send and receive both succeed.
5. Check that SAS, a wrong role and the public path are all refused. Test the
   public path with a real request. A DNS lookup or TCP connection to the public
   endpoint can still succeed when public access is disabled ([EH-S08](#requirements-and-traceability)).

## Business need and platform outcome

The [programme](../../../COVERAGE.md) requests a reusable Event Hubs streaming
platform (EH-S01). The recommended outcome is a governed shared interface for
eligible producers and stream consumers, with explicit platform and consumer
boundaries. Microsoft describes Event Hubs as an event streaming platform
(EH-S03). A business sponsor, estate, baseline, target and measurable outcomes
are unverified. Programme agreement is not approval of this design.

## Applicability and boundaries

Consider this platform for event streaming. Assess brokered messaging separately
using the [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
and [Service Bus design](azure-service-bus-messaging-platform.md).

The platform recommends shared service configuration and operating interfaces.
It does not provide an analytics pipeline, workload solution, event schema or
business workflow. Consumers own event interpretation, processing, business
recovery and end-to-end validation.

This design assumes that:

- consumers can supply data classification, traffic and access needs
- enterprise teams can provide landing zone placement, identity, network,
  governance and monitoring.

Verify service, tier, regional availability, limits and client compatibility for
your context. Platform and dependency owners must confirm these inputs. Without
them, placement, price and service expectations cannot be agreed.

Onboarding constraint (EH-S05): require consumers to use current SDKs, such as:

- .NET `Azure.Messaging.EventHubs`
- Java `com.azure:azure-messaging-eventhubs`
- Python `azure-eventhub`
- JavaScript `@azure/event-hubs`.

`WindowsAzure.ServiceBus` was retired for Event Hubs on 30 September 2026.
`Microsoft.Azure.EventHubs` and the Java `com.microsoft.azure:azure-eventhubs`
library are legacy.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload producers submit events, consumer teams read streams and operators manage the platform. Protocols, API and client versions, eligibility and onboarding interface are unverified. | Platform and consumer owners. Agreement missing. |
| Variants and prerequisites | Shared and separately isolated streaming services are candidates, not supported commitments. Consumers provide classification, access, rate and retention needs. Enterprise identity, network and governance are external. Tier and regional support are unverified. | Platform, network, identity and consumer owners. Evidence missing. |
| Service expectations | Availability, support hours, response times, delivery and ordering expectations, capacity, retention, replay needs, recovery time objective (RTO) and recovery point objective (RPO) are TBD. No service commitment is offered. | Service owner. Agreement missing. |
| Ownership | Platform recommends service administration and shared operations. Consumers own processing, progress tracking and payloads. Enterprise teams provide dependencies. Provider escalation and exact hand-offs are TBD. | Roles recommended, not assigned. |

## Requirements and traceability

EH-S01 establishes the requested scope, not approved enterprise service
requirements. The needs below are derived design prompts. Their authority and
acceptance criteria require owner agreement. Guardrails are repository
requirements, conditional on their scope, not evidence of enforcement.

No source check is recorded for this document: its front matter says
`sources_checked: null`, and no claim file exists in `sources/claims/` for
Event Hubs. Where a row below says "Opened", the author read the page on that
date. That is a note, not a verified check, and the product statements stay
unverified until `evidence-verifier` reviews them.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| EH-S01 | [Programme](../../../COVERAGE.md), agreed for delivery 2026-12-08 | Catalogue scope only. The adopting organisation supplies its own requirements. |
| EH-S02 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository files. Applicability assessed below, revision unverified. |
| EH-S03 | [Event Hubs overview](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-about) | Opened and checked 2026-12-08. Supports event streaming. |
| EH-S04 | [Integration patterns](../../patterns/integration/README.md) | Event Hubs module exists. [Buildable pattern](../../patterns/integration/private-event-hubs.md). Test scope is described above. |
| EH-S05 | [Event Hubs SDKs](https://learn.microsoft.com/en-us/azure/event-hubs/sdks) | Opened and checked 2026-12-08. Current, legacy and retired client libraries. |
| EH-S06 | [Reliability in Event Hubs](https://learn.microsoft.com/en-us/azure/reliability/reliability-event-hubs), [geo-replication](https://learn.microsoft.com/en-us/azure/event-hubs/geo-replication) and [geo-disaster recovery](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-geo-dr) | Opened 2026-12-08. Ordering, zones and regional recovery. |
| EH-S07 | [Quotas](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas), [features](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-features) and [scalability](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-scalability) | Opened 2026-12-08. Tiers, limits, partitions, retention and checkpoints. |
| EH-S08 | [Entra authorisation](https://learn.microsoft.com/en-us/azure/event-hubs/authorize-access-azure-active-directory), [shared access signatures](https://learn.microsoft.com/en-us/azure/event-hubs/authenticate-shared-access-signature) and [private endpoints](https://learn.microsoft.com/en-us/azure/event-hubs/private-link-service) | Opened 2026-12-08. Identity and private connectivity. |
| EH-S09 | [Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-hubs) | Opened 2026-12-08. Recommendations, with errors and conflicts recorded in the [resource standard](../../standards/event-hubs.yaml). |
| EH-S10 | [Customer-managed keys](https://learn.microsoft.com/en-us/azure/event-hubs/configure-customer-managed-key) | Opened 2026-12-08. Encryption at rest and key limits. |
| EH-S11 | [Minimum TLS version](https://learn.microsoft.com/en-us/azure/event-hubs/transport-layer-security-configure-minimum-version) | Opened 2026-12-08. Transport settings and the namespace properties response. |
| EH-S12 | [Premium overview](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-premium-overview) | Opened 2026-12-08. No migration from Standard to Premium. |
| EH-S13 | [Diagnostic settings](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings) | Opened 2026-12-08. Log collection and event hub destinations. |

Each requirement becomes the [resource standard](../../standards/event-hubs.yaml)
IDs below. Where a row says "none", the requirement is design only. No
standard sets it, and the criteria are the owner's input.

| Requirement ID | Becomes | Criteria that the standard sets |
| --- | --- | --- |
| EH-REQ-001 | None, design only | None |
| EH-REQ-002 | EH-STD-001, EH-STD-002, EH-STD-003, EH-STD-004, EH-STD-005, EH-STD-008 | Each of those IDs holds on the planned namespace. |
| EH-REQ-003 | EH-STD-006, EH-STD-009, EH-STD-010, EH-STD-011 | Each of those IDs holds. Recovery, availability and delivery have no EH-STD. |
| EH-REQ-004 | EH-STD-007 | Each of those IDs holds. Capacity, throughput and budget have no EH-STD. |
| EH-REQ-005 | None, design only | None |

| Requirement ID | Need and source | Acceptance criteria | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| EH-REQ-001 | Provide streaming interfaces and ownership (EH-S01, EH-S03) | Gap: eligible consumers, client versions and the contract are not set. The service owner supplies them. | Contract, EH-DEC-001. [Pattern](../../patterns/integration/private-event-hubs.md) | Consumer access and interface tests missing. Platform owner. |
| EH-REQ-002 | Control paths and protect events and access (EH-S01, EH-S02) | EH-STD-001 to EH-STD-005 and EH-STD-008, so GR-001 and GR-002 by scope. Gap: permitted flows and role assignments are not set. The security and network owners supply them. | EH-DEC-002. [Pattern](../../patterns/integration/private-event-hubs.md) | Positive and negative access, network and protection evidence missing. Security and network owners. |
| EH-REQ-003 | Provide operable and recoverable service (EH-S01) | EH-STD-006, EH-STD-009, EH-STD-010 and EH-STD-011. Gap: availability, delivery, retention, replay needs, RTO, RPO and escalation are not set. The service owner supplies them. | EH-DEC-003. [Pattern](../../patterns/integration/private-event-hubs.md) | Failure and recovery exercises and operational acceptance missing. Operations owner. |
| EH-REQ-004 | Manage capacity, performance and cost (EH-S01, EH-S02) | EH-STD-007, so GR-003. Gap: event rates, throughput, latency, budget and the approved tag values are not set. The finance and governance owners supply them. | EH-DEC-004. [Pattern](../../patterns/integration/private-event-hubs.md) | Load and cost reconciliation missing. Platform and finance owners. |
| EH-REQ-005 | Trace changes, controls and evidence (EH-S01, EH-S02) | Gap: review gates and version-specific evidence are not set. The repository owner supplies them. | EH-DEC-005. Deployment and guardrails | Engineering, security and operations reviews missing. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and EH-DEC-001–005 | This design v0.3, derived from EH-S01–04. Enterprise authority unverified | EH-REQ-001–005. Service owner to agree criteria and decision rights. |
| Pattern and component | EH-S04 pattern index. [`infra/terraform/modules/integration/event-hubs/`](../../../infra/terraform/modules/integration/event-hubs/README.md) exists and is not versioned | EH-REQ-001–005. Engineering to agree a revision. |
| Guardrails and controls | EH-S02 repository files, working-tree revision unverified. [Control inventory](../../../infra/policy-as-code/README.md) | EH-REQ-002, 004–005. Policy owner to establish applicable coverage. |
| Deployment, tests and evidence | [Single-service root](../../../infra/terraform/examples/event-hubs/README.md) and mock-provider tests exist. The [11 December record](../../../infra/tests/azure/event-hubs/evidence-2026-12-11.md) reports selected Standard checks at b7f4148. It sent no events. The [diagnostics record](../../../infra/tests/azure/event-hubs/evidence-2026-12-12-diagnostics.md) is blocked without a run. Client paths, telemetry and regional recovery remain open. The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter | EH-REQ-001–005. Engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed cross-artefact source
of truth was identified. The repository owner is to confirm provenance and
revision. Links and IDs do not prove implementation.

## Platform architecture

### Topology and flows

The logical view follows one event through an event hub. Arrows show data
flow. Each consumer group reads independently. For an Advanced Message Queuing Protocol (AMQP) application,
the reader records progress in a separate checkpoint store.

![Producers publish to partitions in one event hub. Two consumer groups read independently and save their own progress.](../../diagrams/event-hubs-platform-logical.drawio.svg)

A slow reader can fall behind without stopping the other. Size retention for
the longest interruption and replay period across both groups.

The deployment view shows the [private pattern](../../patterns/integration/private-event-hubs.md#logical-diagram)
in one region. Here arrows show which component initiates a connection or
sends telemetry. Only the private endpoint sits in the subnet. The namespace
is an Azure service outside the virtual network.

![Workloads reach Event Hubs through private DNS and a private endpoint. Operators use the management plane. Diagnostic settings send logs to a separate workspace.](../../diagrams/event-hubs-platform-deployment.drawio.svg)

These are reference views for architects, version 1, 12 December 2026.
The platform architect adapts them to the selected network and service
boundaries. Configure client identity, the checkpoint store and monitoring
separately. The test kit does not demonstrate these end-to-end flows.

Editable sources are the [logical view](../../diagrams/event-hubs-platform-logical.drawio)
and [deployment view](../../diagrams/event-hubs-platform-deployment.drawio).

#### Ordering and progress

- Ordering applies only within a partition. Consumers must not assume order
  across an event hub (EH-S06).
- Consumers read by position within the retention period. With AMQP, saving
  checkpoints is the consumer's job (EH-S07). Record a checkpoint after the
  business change succeeds. A restart before that checkpoint can deliver the
  event again. Checkpointing first can skip unfinished work on restart.
  Test both failure points using a stable event ID.
  [Event processor checkpoints](https://learn.microsoft.com/azure/event-hubs/event-processor-balance-partition-load).

The component kit runs Standard without an authorised producer or consumer.
Runtime audit logs require Premium or Dedicated. Use an authorised client on
a supported tier to send and receive an event, then query the destination
workspace before claiming runtime audit coverage.
[Event Hubs monitoring](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs).

#### Retention

> **Data loss:** events are removed when their retention period expires, whether
> or not a consumer has read them. A consumer outage longer than retention loses
> data (EH-S07).

- Set retention for each event hub so it exceeds the longest consumer outage and
  replay window you plan for.
- Microsoft's features page gives a default of 1 hour. The module has no
  default and requires `message_retention_days`.
- A retention change also applies to existing events. Do not shorten it during
  an incident (EH-S07).

#### Availability zones

- In a supported region, Basic, Standard and Premium namespaces get zone
  redundancy automatically. For Dedicated, request it when creating the
  cluster and retain at least three capacity units (EH-S06).
- The service guide (EH-S09) lists fewer tiers. Use the
  [service reliability guidance](https://learn.microsoft.com/en-us/azure/reliability/reliability-event-hubs)
  for tier selection and confirm the target region and namespace properties
  before relying on zone redundancy. Zones do not cover a regional outage.
- Older non-zone-redundant namespaces cannot be converted in place. Create a
  new namespace, provision its identities and private paths, and migrate
  producers and consumers. Events in the old namespace are not transferred
  automatically. Drain or replay retained events, reconcile checkpoints and
  verify the actual zone-redundant configuration before decommissioning the
  original ([service reliability guidance](https://learn.microsoft.com/en-us/azure/reliability/reliability-event-hubs)).

#### Regional recovery

Recovery to another region is manual. Microsoft does not fail over for you
(EH-S06). No option is selected or designed here.

| Option | Tiers | Copies events | What to watch |
| --- | --- | --- | --- |
| Geo-replication, asynchronous | Premium and Dedicated | Yes | A forced promotion can lose recent events, and lost data cannot be recovered. The primary throttles incoming events when replication lag passes the maximum you set. |
| Geo-replication, synchronous | Premium and Dedicated | Yes | A forced promotion is not expected to lose data. Write latency is substantially higher, and an outage in any secondary region stops writes. |
| Metadata geo-disaster recovery | Standard and higher | No | Events stay in the primary region. Entra role assignments on entities are not copied, so create them on the secondary in advance. |

**Choose the promotion method before an outage.** A
[planned promotion](https://learn.microsoft.com/en-us/azure/event-hubs/use-geo-replication)
waits for both regions to catch up. Allow for a pause in publishing.
If the primary is unavailable, forcing promotion can discard events that
have not replicated. Record who can accept that loss.

| Consumer | Recovery design for geo-replication |
| --- | --- |
| Kafka | Event Hubs replicates committed offsets. On reconnect, check the last committed position and reconcile any gaps or duplicates. |
| AMQP or Event Hubs SDK | Make checkpoint data available in the recovery region, not merely the storage endpoint. Use a supported client and save a new checkpoint after pairing, before a forced promotion. Rehearse reading it from the secondary region. |

Follow the [checkpoint guidance](https://learn.microsoft.com/en-us/azure/event-hubs/geo-replication).
Use a stable event ID so replay cannot apply the same business change twice.
Rehearse a duplicate delivery and a missing event separately. Deduplication
cannot recover a lost event. Agree a replay source or accept the gap explicitly.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Event Hubs streaming service | Recommended shared event streaming interface, EH-REQ-001–005 | Stream ingestion and consumption (EH-S03). Resource arrangement and client versions TBD. | Platform owner to be agreed. End-to-end client access needs a separate test. |
| Producer and stream reader | External workload integration, EH-REQ-001, 003–004 | Event contract, processing progress and failure handling supplied by consumer | Consumer owner unassigned. Compatibility unverified. |
| Identity and connectivity | Access and network boundary, EH-REQ-002 | External identity, permissions, routes and DNS zone. The [namespace test](../../../infra/tests/azure/event-hubs/evidence-2026-12-11.md) checked endpoint approval. Client DNS and connectivity still need verification. | Identity and network owners unassigned. |
| Telemetry and governance | Operations and cost, EH-REQ-003–005 | External alerting, cost allocation, policy and incident processes | Operations and governance owners unassigned. |

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner provides placement and scopes. Platform owner agrees dependencies. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter. |
| Identity | Identity owner supplies lifecycle and access. Platform owner requests scoped permissions. Consumer uses an approved Entra identity (EH-DEC-002). | Microsoft documents Entra data roles at namespace, event hub or consumer group scope, and SAS can be disabled (EH-S08). Client support and assignments unverified. |
| Networking | Network owner supplies approved paths, routing and the `privatelink.servicebus.windows.net` DNS zone. Consumer validates its path. | Private endpoints and disabling public access are documented for Standard and higher (EH-S08). Paths and DNS are untested. |
| Governance | Governance owner agrees policy scope, tags, exceptions and review. | Assignments, supported resource types and effects unverified. |
| Monitoring | Operations owner agrees signals, retention, alerts, security alerts and incident routes. Consumers supply responders. | An untested [runbook](../../runbooks/event-hubs.md) lists signals. Integration, thresholds and routes are not set. The module creates no diagnostic settings. |

These are recommended responsibilities, not assigned owners or implemented
enterprise integrations.

Plan for three network and logging effects:

- **Private access can block other Azure services**, including the portal,
  logging and metrics services (EH-S08). A trusted Microsoft services bypass
  exists. The module leaves it off. The security owner decides each exception.
- **This namespace as a diagnostic destination is an untested risk.** Azure
  Monitor needs that bypass when network restrictions apply, and uses a SAS
  authorisation rule (EH-S13). We found no Microsoft statement that this works
  with SAS disabled. See the
  [pattern's dependencies](../../patterns/integration/private-event-hubs.md#assumptions-dependencies-and-constraints).
  Test it before onboarding diagnostic data. Do not turn SAS on without an
  approved exception.
- **Geo-replication changes DNS.** Microsoft advises a private endpoint in each
  region and a separate `privatelink.servicebus.windows.net` zone per region,
  linked only to that region's virtual network (EH-S06). The network owner must
  decide and record the layout.

## Technical design and decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| EH-DEC-001 | EH-REQ-001 | Recommend a shared streaming contract with separately governed producers and readers. Central ownership aids consistency but introduces shared dependencies and [namespace limits](#alternatives-and-variants). | Recommended (EH-S03). Contract and isolation unapproved. | Platform owner unassigned. |
| EH-DEC-002 | EH-REQ-002 | Recommend Entra data roles at the narrowest scope that works, and the network and encryption settings in EH-STD-001 to EH-STD-005 and EH-STD-008. Record any exception, such as a client that can only use SAS. Isolation adds dependency and cost. | Recommended under GR-001 and GR-002. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (an architecture decision record) is Recommended, not accepted. Product support documented (EH-S08, EH-S11), not tested. | Security and network owners unassigned. |
| EH-DEC-003 | EH-REQ-003 | Agree recovery, retention, replay needs and consumer progress responsibilities before onboarding. Protection costs and consumer complexity depend on the choices. | Recommended. Recovery options documented (EH-S06, EH-S07), but none is selected, designed or exercised. | Operations owner unassigned. |
| EH-DEC-004 | EH-REQ-004 | Forecast event rates and allocate shared costs. Isolation and capacity choices may increase expenditure. | Recommended. No measurements or budget. | Platform and finance owners unassigned. |
| EH-DEC-005 | EH-REQ-005 | Require versioned engineering, control and operational evidence before promotion. | Recommended. A service module exists, with a test record but no service approval. | Engineering owner unassigned. |

For EH-DEC-002, producers need the `Azure Event Hubs Data Sender` role and
consumers need `Azure Event Hubs Data Receiver`. The module cannot turn SAS or
public network access back on. An approved exception for either needs another
way to deploy.

Consequential placement, isolation and recovery choices may need an ADR. The
[ADR catalogue](../../standards/decisions/README.md) contains no accepted
integration decision. Exceptions require scope, rationale, risk, compensating
controls, accountable approver, review or expiry and dated approval. None is
evidenced.

### Tier and partition choices

**Make these before you create anything.** They are hard or impossible to
change:

- Microsoft does not support migrating a Standard namespace to Premium
  (EH-S12). In the module, changing `sku` between Standard and Premium
  **replaces the namespace and deletes its event hubs, consumer groups and
  retained events**. Read
  [the module warning](../../../infra/terraform/modules/integration/event-hubs/README.md#changing-the-tier-can-delete-your-events).
- Partition counts are fixed at creation on Basic and Standard. On Premium and
  Dedicated they can only increase, and an increase changes how partition keys
  map to partitions, which can affect ordering (EH-S07).
- Customer-managed keys need Premium or Dedicated and a new or empty namespace
  (EH-S10). The module cannot apply them.

| Limit (EH-S07) | Standard | Premium |
| --- | --- | --- |
| Pick it when | The limits in this column meet your forecast | You need more than these Standard limits, geo-replication, customer-managed keys or isolated compute and memory |
| Capacity per namespace | 1 to 40 TUs, shared by all event hubs | 1, 2, 4, 6, 8, 10, 12 or 16 PUs |
| Event hubs per namespace | 10 | 100 per PU |
| Consumer groups per event hub | 20 | 100 |
| Partitions per event hub | 32 | 100, and 200 per PU across the namespace |
| Maximum retention | 7 days | 90 days |
| Maximum publication, single event or batch (EH-S07) | 1 MB | 1 MB |
| Geo-replication | No | Yes |
| Metadata geo-disaster recovery | Yes | Yes |

Basic has no private endpoints (EH-S08), so the module rejects it. Dedicated is
not designed here. Premium is not available in all regions (EH-S12).

Moving from Standard to Premium does not increase the publication limit.
For a larger payload, consider a reference to separately secured storage.
Allow for access checks, retention and recovery of the referenced object.
If that design cannot meet the requirement, assess Dedicated separately.

To size partitions for each event hub (EH-S07):

1. Get the peak events per second, average payload size, outgoing volume and
   latency sensitivity from the producer and consumer owners.
2. Divide peak ingress and egress by the rate per partition, and take the larger
   result. Microsoft's starting rates are about 1 MB/s in and 2 MB/s out on
   Standard, and about 1 to 2 MB/s in and 2 to 5 MB/s out on Premium.
3. Allow at least one partition for each consumer instance you need in parallel
   within a consumer group.
4. Load test. On Standard, test before you rely on the count, because you cannot
   raise it later.

A TU allows up to 1 MB/s or 1,000 events per second in, and 2 MB/s or 4,096
events per second out (EH-S07).

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared streaming service | EH-REQ-001–004, EH-DEC-001 | Recommended candidate for common governance. Contention, isolation and allocation require assessment. |
| Separately operated streaming services | EH-REQ-002–004, EH-DEC-001 | Candidate for differing trust or ownership needs, with more operations and potential cost. No selection. |
| Brokered messaging platform | EH-REQ-001, EH-DEC-001 | Consider [Service Bus](azure-service-bus-messaging-platform.md) for a messaging need. Stream and message semantics must be assessed rather than assumed equivalent. |

Namespace limits bound the shared option. On Standard, one namespace holds 10
event hubs with 20 consumer groups each, and every tenant shares its TUs. Premium
allows 200 partitions per PU across the namespace (EH-S07). The module does not
check the event hub, consumer group or namespace partition limits.

## Security and threat model

Assets include event content, access credentials, service configuration,
consumer progress records and telemetry. Trust boundaries are producer/service,
reader/service, operator/management and external dependency paths. A formal
threat model and risk acceptance are missing. The security owner is to lead the
assessment.

| Risk ID | Requirement and control | Recommended mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| EH-TH-001: unauthorised event access or injection | EH-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Entra data roles and the settings in EH-STD-001 to EH-STD-005. Security, identity and network owners. | Permitted and denied access and path tests missing. | Compromise or misconfiguration. Acceptance and owner unverified. |
| EH-TH-002: event exposure in transit or at rest | EH-REQ-002, GR-002 | Assess classification, encryption, key lifecycle and transport. Security and data owners. | Configuration and endpoint verification missing. | Minimum TLS (EH-S11) and encryption at rest with Microsoft-managed keys (EH-S10) are documented. Customer-managed keys need Premium or Dedicated and a new or empty namespace (EH-S10). Residual exposure not assessed. |
| EH-TH-003: misconfiguration, outage, excessive traffic or lost progress | EH-REQ-003–005, applicable GR-001 and GR-003 | Change review, alerts, capacity and recovery planning. Platform, consumer and operations owners. | Incident and recovery exercises missing. | Shared-service and consumer impact. Risk acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| EH-REQ-001–005 | [Private Event Hubs](../../patterns/integration/private-event-hubs.md), module available, Standard test kit run recorded | Single-region Standard or Premium only. No diagnostic settings, customer-managed key or TLS 1.3. Engineering owner to validate it for the intended configuration. |

If your baseline needs TLS 1.3, do not use the module without an approved
exception or another way to set it. Add diagnostic settings outside the module
before use, as described in [Start here](#start-here).

## Well-Architected Framework and evidence

This is a platform design lens, not certification. The
[five-pillar reference](https://learn.microsoft.com/azure/well-architected/pillars)
was opened 2026-12-08, with no recorded check. EH-S03, EH-S05 to EH-S13 are the
product sources opened. Behaviour they do not cover needs verification. Service guide
items are answered in the [resource standard](../../standards/event-hubs.yaml).

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | EH-REQ-003, EH-DEC-003 | Zone and regional options are documented (EH-S06). Availability targets, delivery expectations and regional design are not decided. Consumers own business recovery and progress. |
| Security | EH-REQ-002, EH-DEC-002 | Identity and private access are documented (EH-S08). Isolation and a threat review are outstanding. Private paths add dependencies. |
| Cost Optimization | EH-REQ-004, EH-DEC-004 | Cost drivers are listed below. Pricing was not checked and allocation is not designed. |
| Operational Excellence | EH-REQ-003, 005, EH-DEC-003, 005 | Shared monitoring and change control add coordination. The runbook is untested and escalation is missing. |
| Performance Efficiency | EH-REQ-004, EH-DEC-004 | Event rates, limits, processing lag and consumer scaling need representative testing. No benchmark exists. |

Cost drivers to estimate:

- Tier, capacity and the number of separate namespaces.
- Capture, which saves copies of events to storage. It is priced separately on
  Standard and included in Premium (EH-S07).
- Regional recovery. Geo-replication adds second-region capacity and data
  transfer. Metadata geo-disaster recovery needs a second namespace (EH-S06).
- Private endpoints.
- Auto-inflate, a Standard feature that raises TUs automatically and
  [does not lower them](https://learn.microsoft.com/azure/event-hubs/event-hubs-auto-inflate).
- A move from Standard to Premium, which needs a new namespace (EH-S12). Applying
  a tier change through the module
  [deletes events](../../../infra/terraform/modules/integration/event-hubs/README.md#changing-the-tier-can-delete-your-events).

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree interface, isolation, access and support, and assess capacity. | Supply owner, classification, rates, retention, semantics and test needs. Validate integration. | Contract, supported clients and acceptance missing. |
| Operations | Monitor service, capacity, cost and incidents. Coordinate recovery and provider escalation. | Monitor processing progress and business failures. Own downstream escalation and recovery. | Untested [runbook](../../runbooks/event-hubs.md). Support hours, targets and recovery exercise missing. |
| Change and transition | Assess version, dependency and control impact. Communicate, and plan migration and rollback with triggers. | Test compatibility, progress handling and cutover. Agree impact. | Baseline, migration plan and approval missing. If events or progress cannot be reversed, agree forward recovery before change. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, expiry and review. Publish a retirement plan. | Accept owned risk and migrate by an agreed date. | No exception, notice period or retirement approved. |
| Offboarding | Revoke access and retire resources only after authorised retention and disposal checks. | Confirm dependencies, data ownership and disposal authorisation. | Process and evidence missing. |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The GR-001 to GR-004 rows under [Deployment and guardrails](#deployment-and-guardrails) describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify producer and reader identities, data roles and credentials. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify security logs, event replay and checkpoint recovery, and retained copies. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify SDK support, reviewed retention changes and namespace drift. |

The [service control inventory](../../../infra/policy-as-code/EventHubs.md) maps GR-004 local-authentication-off coverage.
Count that setting once alongside GR-002. Effective grants and key rejection remain unproved.

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

The [private Event Hubs pattern](../../patterns/integration/private-event-hubs.md)
has a [service module](../../../infra/terraform/modules/integration/event-hubs/README.md)
and [single-service root](../../../infra/terraform/examples/event-hubs/README.md).
Cross-domain composition belongs only in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
currently limited to base networking and optional network candidates. State, backend and dependency owners are not agreed.
Engineering and the repository owner must agree them.

| Requirement | Pattern and component | Root and dependencies | Evidence and owner |
| --- | --- | --- | --- |
| EH-REQ-001–005 | [Pattern](../../patterns/integration/private-event-hubs.md) and Event Hubs service module. | Single-service root. Identity, network, telemetry and governance external. | [Azure test](../../../infra/tests/azure/event-hubs/evidence-2026-12-11.md) covers selected settings and drift. The [12 December diagnostics review](../../../infra/tests/azure/event-hubs/evidence-2026-12-12-diagnostics.md) was blocked before a run. Client paths and runtime audit log delivery remain open. |

GR-002 and GR-003 are relevant to integration. GR-001 also applies to workload
and shared network paths in scope. Private endpoints need Standard or higher
(EH-S08). Microsoft built-in policy definitions exist for Event Hubs
([policy reference](https://learn.microsoft.com/en-us/azure/event-hubs/policy-reference)).
The [Event Hubs policy inventory](../../../infra/policy-as-code/EventHubs.md)
maps Checkov, OPA and repository Azure Policy definitions to specific
namespace properties. Azure Policy assignment and private client reachability
still need evidence. The
[guardrail coverage register](../../standards/all-resources/coverage.yaml), entry
`integration/event-hubs`, records which controls exist and their gaps.

| Requirement and guardrail intent | Action |
| --- | --- |
| EH-REQ-002, GR-001: approved paths and conditional private access | Network owner tests paths and DNS. Policy and engineering owners assess lifecycle controls. |
| EH-REQ-002, GR-002: encryption, transport and identity | Security and policy owners verify product capabilities, controls and endpoint settings. |
| EH-REQ-004, GR-003: cost-allocation tags | Governance and engineering verify taggable resources, values and cost attribution. |

Inventory: [policy-as-code](../../../infra/policy-as-code/README.md). Repository
files are not proof of assignment or runtime compliance.

## Promotion gates and acceptance

Recommended gates require agreement with the repository owner. All remain open.

| Gate | Required evidence | Accountable review and outcome |
| --- | --- | --- |
| Design review | Scope, sources, requirements, contract and open items reviewed. | Platform architect and service owner. Unverified. |
| Architecture approval | Design, trade-offs, threat model and exceptions accepted. | Architecture, security, engineering and operations each review separately. No acceptance evidenced. |
| Deployable | Versioned component, entrypoint, controls, tests, dependencies and runbooks reviewed. | Engineering, security and operations separately. No acceptance evidenced. |
| Environment deployment and operational acceptance | Separate authorisation, live configuration, assignment, connectivity and recovery evidence for the intended environment. | Environment owner, security and operations separately. No authorisation or acceptance evidenced. |

Architecture approval does not require a live deployment and does not prove
deployability. Deployability does not prove deployment or operational acceptance.

## Validation checklist

On 2026-12-08 the author compared the design's relative link targets with the
repository file inventory and inspected the template headings and pillar
coverage. No automated link checker or tests were run then, and the working-tree
revision is unverified. EH-S03, EH-S05 and the five-pillar URL were opened
2026-12-08, with no recorded check. EH-S06 to EH-S09 were added from a documentation check on the
same date, and EH-S10 to EH-S13 in a later revision that day. The later test
record covers one namespace. It does not establish service acceptance.

- [ ] Agree sourced needs, criteria, contract, owners and traceability.
- [ ] Verify product support, interfaces, limits and region against Microsoft
  Learn. Request evidence-verifier review for uncertain claims.
- [ ] Review threats, controls, exceptions and residual risk.
- [ ] Validate Well-Architected Framework (WAF) trade-offs, patterns, deployment
  and guardrail lifecycle.
- [ ] Agree onboarding, migration, rollback, recovery and offboarding.
- [ ] Obtain separate architecture, security, engineering and operations reviews.

## Open items

| ID | Related IDs | Gap and action | Owner | Evidence and status |
| --- | --- | --- | --- | --- |
| EH-OPEN-001 | EH-REQ-001–005 | Agree requirements, service contract, owners, regions, baseline, targets and decision rights. | Service and repository owners | Owner agreement missing. Open. |
| EH-OPEN-002 | EH-DEC-001–004 | Confirm the documented behaviour (EH-S06 to EH-S13) for the intended tier, region and clients. Resolve the recorded Microsoft conflicts. Check SLA (service level agreement), pricing, region availability, Schema Registry and Kafka compatibility. | Platform architect and evidence-verifier | Core sources opened 2026-12-08. Listed checks open. |
| EH-OPEN-003 | EH-REQ-002, EH-TH-001–003 | Complete threat model, flow validation, controls and risk acceptance. | Security, network and policy owners | Assessment and tests missing. Open. |
| EH-OPEN-004 | EH-REQ-001–005 | Agree state, controls, operational plans and versioned Azure tests. Resolve module gaps (diagnostic settings, customer-managed keys, TLS 1.3). Coordinate cross-area work with the repository owner. | Engineering and operations owners | One test run recorded. Service acceptance remains open. Open. |
| EH-OPEN-005 | EH-REQ-005 | Review both reference views against the selected placement and agree independent promotion reviews and source revisions. | Architecture and repository owners | Reference views provided. Review and approval remain open. |

## Related artefacts and sources

- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md).
  Its detailed product claims require independent source verification.
- [Identity platform design](../security/platform-identity-access.md),
  [private connectivity design](../networking/private-service-connectivity-platform.md)
  and [monitoring design](../management/azure-monitor-platform.md): recommended
  dependencies.
- [Private Event Hubs pattern](../../patterns/integration/private-event-hubs.md),
  with Terraform and a recorded test kit run.
- [Operations and recovery runbook](../../runbooks/event-hubs.md), untested,
  and [Microsoft recommendations and our answer](../../standards/event-hubs.md#also-advised-by-microsoft).
- Microsoft publishes a Well-Architected service guide for Event Hubs (EH-S09).
  This repository has no Event Hubs workload composition.
