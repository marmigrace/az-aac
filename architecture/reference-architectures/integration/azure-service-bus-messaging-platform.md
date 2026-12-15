---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Service Bus messaging platform

This design describes a shared Azure Service Bus platform. Service Bus is a
message broker: a sending application hands a message to the broker, and the
broker holds it until a receiving application takes it. The repository supplies a Premium namespace module and a runnable Terraform example. Begin at [Start here](#start-here).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration, with networking, security, governance and management dependencies |
| Owner | Platform service owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08, repository context. Product pages checked during authoring and review fixes |

## Business need and platform outcome

The [programme](../../../COVERAGE.md) requests a reusable Service Bus messaging
platform (SB-S01). The recommended outcome is a governed shared service with
clear platform and consumer boundaries. Eligible teams use it to send and
receive messages in two ways (SB-S03):

- A queue holds each message for a receiver. Several receivers can share the
  work of one queue.
- A topic delivers messages to subscriptions. A subscription is a named, separate
  entity that a receiver reads like a queue. Use a topic when several receivers
  each need their own copy. This is publish/subscribe.

A business sponsor, estate, baseline, target and measurable outcomes are
unverified. Programme agreement is not approval of this design.

## Start here

Start with the [Service Bus standard](../../standards/service-bus.md) and the
[brokered messaging pattern](../../patterns/integration/servicebus-standard.md).
The [Terraform example](../../../infra/terraform/examples/service-bus/README.md)
configures a private Premium namespace. Its tests use mock providers. The
[coverage register](../../resource-coverage.yaml) records no Azure test kit
for Service Bus. A direct apply and destroy of the example on 2026-12-15 is its
only deployment evidence.

A namespace is the container for your queues and topics. Before you create one:

1. Check that Service Bus fits. See [Applicability and boundaries](#applicability-and-boundaries).
2. Collect inputs: data classification, message size and volume, producers and
   receivers, ordering and duplicate needs, region, recovery targets, budget and
   tag values.
3. Read [Check these data-loss risks](#topology-and-flows). Some choices cannot
   be changed after creation.
4. Reject the minimal module if sessions, broker duplicate detection, forwarding, customer-managed keys or regional recovery are required.
   These need a reviewed component change or separate profile. Application idempotency remains required.
   Decide the tier, queue or topic, and network path. See
   [Technical design and decisions](#technical-design-and-decisions).
5. Ask the platform, network, identity, security, operations and finance owners.
   None is appointed in this repository.
6. Read Microsoft's
   [secure deployment guidance](https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus).
7. After your own authorised setup, run the
   [minimum checks](#minimum-checks-after-setup).

## Applicability and boundaries

Use this platform when a receiver must act on a message, such as an order queued
for a fulfilment worker. Consider another service in these cases
([Microsoft comparison](https://learn.microsoft.com/azure/service-bus-messaging/compare-messaging-services)):

| Need | Consider |
| --- | --- |
| A stream of telemetry or events that consumers can replay | [Event Hubs design](azure-event-hubs-streaming-platform.md) |
| Notice that something changed, routed to handlers that react | [Event Grid design](azure-event-grid-platform.md) |

The [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
compares them. Also do not use Service Bus as the store of record for messages,
because it has no backup or restore for message data. Receivers must tolerate a
message arriving again when a PeekLock expires or completion fails. Record
the message ID with the business change before completing the message. On
redelivery, use that record to avoid repeating the change. With
ReceiveAndDelete, the broker settles on send and a failed transfer can lose
the message. [Receive modes and settlement](https://learn.microsoft.com/azure/service-bus-messaging/message-transfers-locks-settlement).

The platform recommends shared service configuration and operating interfaces.
It does not recommend an application, business workflow or message schema.
Consumers own message content, processing, business recovery and end-to-end
validation.

This design assumes that consumers can supply data classification, traffic and
access needs. It assumes that enterprise teams can provide landing-zone
placement, identity, network, governance and monitoring. Verify service, tier,
regional availability, limits and client compatibility for the intended
context. Platform and dependency owners must confirm these inputs. Without them,
placement, price and service expectations cannot be agreed.

Onboarding constraint (SB-S05): the SBMP protocol (Service Bus Messaging
Protocol) and the `WindowsAzure.ServiceBus`, `Microsoft.Azure.ServiceBus` and
`com.microsoft.azure.servicebus` libraries were retired on 30 September 2026.
Require consumers to use `Azure.Messaging.ServiceBus` (.NET) or
`com.azure:azure-messaging-servicebus` (Java).

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload producers (senders) and receivers use a queue or topic. Operators manage the platform. Protocols, API and client versions, eligibility and onboarding interface are unverified. | Platform and consumer owners. Agreement missing. |
| Variants and prerequisites | Queue and topic-based messaging are candidates, not supported commitments. Consumers provide classification, access and traffic requirements. External identity, network and governance dependencies must be agreed. Regional support is unverified. | Platform, network, identity and consumer owners. Evidence missing. |
| Service expectations | Availability, support hours, response times, delivery and ordering expectations, capacity, retention, recovery time objective (RTO) and recovery point objective (RPO) are TBD. No service commitment is offered. | Service owner. Agreement missing. |
| Ownership | The platform recommends service administration and shared operations. Consumers own processing and payloads. Enterprise teams provide dependencies. Provider escalation and exact hand-offs are TBD. | Roles recommended, not assigned. |

## Requirements and traceability

SB-S01 establishes the requested scope, not approved enterprise service
requirements. The needs below are derived design prompts. Their authority and
acceptance criteria require owner agreement. Guardrails (GR) are repository
requirements that apply within their scope. They are not evidence of
enforcement.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| SB-S01 | [Programme](../../../COVERAGE.md), agreed for delivery 2026-12-08, and task request | Scope only. No versioned enterprise requirements record supplied. |
| SB-S02 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository files. Applicability assessed below, revision unverified. |
| SB-S03 | [Service Bus overview](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-messaging-overview) | Opened and checked 2026-12-08. Queues, topics, subscriptions and dead-letter queues. |
| SB-S04 | [Integration patterns](../../patterns/integration/README.md), [Service Bus pattern](../../patterns/integration/servicebus-standard.md) and [Service Bus standard](../../standards/service-bus.md) | Repository guidance, Terraform and offline checks. See [Deployment and guardrails](#deployment-and-guardrails). |
| SB-S05 | [Service Bus performance improvements](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-performance-improvements) | Opened and checked 2026-12-08. Retired protocol and libraries, current SDKs and receive mode risk. |
| SB-S06 | [Message expiration](https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-expiration) | Checked 2026-12-08. Expiry, dead-lettering and automatic entity deletion. |
| SB-S07 | [Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-service-bus) | Retrieved 2026-12-08. The [standard](../../standards/service-bus.md) records the repository answer to its recommendations. |
| SB-S08 | [Secure deployment](https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus), [private endpoints](https://learn.microsoft.com/en-us/azure/service-bus-messaging/private-link-service), [disable local authentication](https://learn.microsoft.com/en-us/azure/service-bus-messaging/disable-local-authentication) | Opened and checked 2026-12-08. |
| SB-S09 | [Tiers](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-premium-messaging), [reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-service-bus), [dead-letter queues](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-dead-letter-queues), [customer-managed keys](https://learn.microsoft.com/en-us/azure/service-bus-messaging/configure-customer-managed-key) | Opened and checked 2026-12-08. |

| Requirement ID | Need and source | Acceptance criteria | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| SB-REQ-001 | Provide messaging interfaces and ownership (SB-S01, SB-S03) | Eligible consumers, versions and contract TBD | Contract, SB-DEC-001, [pattern](../../patterns/integration/servicebus-standard.md) | Consumer access and interface tests missing. Platform owner. |
| SB-REQ-002 | Control paths and protect messages and access (SB-S01, SB-S02) | GR-001 and GR-002 by scope. Flow, access and encryption criteria TBD | SB-DEC-002, pattern | Positive and negative access, network and protection evidence missing. Security and network owners. |
| SB-REQ-003 | Provide operable and recoverable service (SB-S01) | Availability, delivery, RTO, RPO, retention and escalation TBD | SB-DEC-003, pattern | Failure and recovery exercises and operational acceptance missing. Operations owner. |
| SB-REQ-004 | Manage capacity, performance and cost (SB-S01, SB-S02) | Demand, throughput, latency, budget and approved GR-003 values TBD | SB-DEC-004, pattern | Load and cost reconciliation missing. Platform and finance owners. |
| SB-REQ-005 | Trace changes, controls and evidence (SB-S01, SB-S02) | Review gates and version-specific evidence TBD | SB-DEC-005, deployment and guardrails | Engineering, security and operations reviews missing. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and SB-DEC-001–005 | This design v0.1, derived from SB-S01–09. Enterprise authority unverified | SB-REQ-001–005. Service owner to agree criteria and decision rights. |
| Pattern and component | SB-S04. The pattern describes the Premium component | SB-REQ-001–005. Record the deployed module revision when testing in Azure. |
| Guardrails and controls | SB-S02 repository files, working-tree revision unverified. [Control inventory](../../../infra/policy-as-code/README.md) | SB-REQ-002, 004–005. Policy owner to establish applicable coverage. |
| Deployment, tests and evidence | Single-service root and mock tests exist. Azure test evidence is missing. [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter | SB-REQ-001–005. Engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed cross-artefact source
of truth was identified. The repository owner must confirm provenance and
revision. Links and IDs do not prove implementation.

## Platform architecture

### Topology and flows

The figure shows when a Service Bus receiver should complete a message in
Peek-Lock mode and why a second delivery is possible.

![Service Bus delivers under a lock. The receiver commits the work before requesting completion. A message can be delivered again if the lock expires first.](../../diagrams/service-bus-peek-lock-settlement.drawio.svg)

If a receiver commits the work but loses the lock before completion, the next
receiver needs to recognise the work already done. Use a stable operation ID
and record the outcome with the business change. Receive-and-Delete settles
on transfer and has no later completion step. [Microsoft Learn on message settlement](https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-transfers-locks-settlement)
and [editable draw.io source](../../diagrams/service-bus-peek-lock-settlement.drawio).

Recommended logical flow, not implementation:

1. A consumer-owned producer crosses a network and authorisation boundary to
   submit messages to a platform-managed queue or topic.
2. Consumer-owned receivers read their permitted queue or subscription and
   handle their own business processing and failures.
3. Operators cross a separate management boundary to configure and maintain the
   service. Enterprise identity, network, governance and monitoring dependencies
   are external.

Baseline and target topology, including regions and isolation, are unverified.
The product behaviour relied on here is SB-S03's queue and publish/subscribe
capability, SB-S05's client retirements and receive mode risk, SB-S06's expiry
behaviour and the other sourced statements in this design. Other delivery,
ordering, retry, dead-letter handling, transaction, protocol, tier and recovery
behaviour is **unverified** for the intended configuration. Do not infer
guarantees.

#### Check these data-loss risks

Check them for each namespace and entity (queue, topic or subscription) at
onboarding. The defaults are design recommendations, not tested settings.

| Risk | What happens | Recommended default and check |
| --- | --- | --- |
| Time to live (how long a message stays valid) | Expired messages are dropped unless dead-lettering on message expiry is enabled (SB-S06). | Set `dead_lettering_on_message_expiration = true` on each queue or subscription that must retain expired messages. The module defaults it to false. Send a short-lived test message, receive from the entity, and confirm it reaches that queue. |
| Time to live ceiling | The entity default silently shortens a longer message time to live. The Basic tier maximum is 14 days (SB-S06). | Compare the entity value with the longest outage your receivers must survive. |
| `AutoDeleteOnIdle` | The entity is deleted after no client operations for the set period. A `CanNotDelete` lock does not stop this (SB-S06). | For durable entities, set it to its maximum value. Read back the setting. |
| Receive mode | `ReceiveAndDelete` risks losing messages (SB-S05). | Use `PeekLock`, the default, and complete only after processing succeeds. Use `ReceiveAndDelete` only where the consumer owner accepts the loss. |
| Dead-letter queue | It is never cleaned up automatically ([source](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-dead-letter-queues)). | Alert on growth. Before onboarding, name who reviews, replays and completes messages. Nobody is appointed. |
| Topic with no matching subscription | Unverified: the message may be discarded. Assume it is. | Add a catch-all subscription, or test that every message type matches a subscription. |
| Lost namespace or entity | There is no backup or restore for message data. Whether a deleted namespace or entity can be recovered is unverified. Treat deletion as permanent. | Keep the authoritative copy in a data store and plan replay. |
| Regional failure (Premium options) | Metadata Geo-Disaster Recovery copies configuration, not messages. With Geo-Replication, a forced promotion under asynchronous replication can lose data that cannot be recovered ([source](https://learn.microsoft.com/en-us/azure/reliability/reliability-service-bus)). | Choose from your RPO. Decide who may promote or fail over. |

Settle these before creation:

- Premium partition count is set when the namespace is created and
  [cannot change](https://learn.microsoft.com/azure/service-bus-messaging/enable-partitions-premium).
  Messaging units must be a multiple of it, so it also sets the lowest billed
  number.
- Customer-managed keys need Premium and can be enabled only on a new or empty
  namespace. Revoking the key makes the namespace inoperable
  ([source](https://learn.microsoft.com/en-us/azure/service-bus-messaging/configure-customer-managed-key)).
- Moving from Standard to Premium later
  [does not copy message data](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-migrate-standard-premium).
  The tool does not support downgrading, and role assignments are not migrated.

Read the pattern's
[data loss and irreversible choices](../../patterns/integration/servicebus-standard.md#data-loss-and-irreversible-choices)
and [implementation variants](../../patterns/integration/servicebus-standard.md#implementation-variants)
before you create a namespace.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Service Bus namespace | Recommended shared broker, SB-REQ-001–005. Must meet the [standard](../../standards/service-bus.md) | Queues, and topics with subscriptions (SB-S03). Resource arrangement and client versions TBD. | Platform owner unassigned. No deployed evidence. |
| Producer and receiver | External workload integration, SB-REQ-001, 003–004 | Message contract and error handling supplied by consumer | Consumer owner unassigned. Compatibility unverified. |
| Identity and connectivity | Access and network boundary, SB-REQ-002 | Microsoft Entra ID roles, private endpoint, routes and DNS (SB-S08) | Identity and network owners unassigned. |
| Telemetry and governance | Operations and cost, SB-REQ-003–005 | External alerting, cost allocation, policy and incident processes | Operations and governance owners unassigned. |

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner provides placement and scopes. Platform owner agrees dependencies. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter. |
| Identity | Identity owner supplies lifecycle and access. Platform owner requests scoped permissions. Consumers use an approved Microsoft Entra ID identity, preferably a managed identity. | Methods and roles sourced (SB-S08). Management-plane roles not designed. |
| Networking | Network owner supplies approved paths, private endpoint subnet, routing and the `privatelink.servicebus.windows.net` private DNS zone. Consumer validates its path. | Private endpoints need Premium (SB-S08). The Premium component exists. Live client paths remain unverified. Private endpoints can stop other Azure services reaching the namespace, so list those first. |
| Governance | Governance owner agrees policy scope, tags, exceptions and review. | Microsoft built-in policies exist. None is assigned here. Assignments, supported resource types and effects unverified. |
| Monitoring | Operations owner creates a diagnostic setting and alerts, and agrees retention and incident routes. Consumers supply responders. | Resource logs are not stored without a diagnostic setting. Thresholds and live alert evidence remain open. The [runbook](../../runbooks/service-bus-operations.md) is untested. Signals are in the pattern's [Operations](../../patterns/integration/servicebus-standard.md#operations) section. |

These are recommended responsibilities, not assigned owners or implemented
enterprise integrations.

## Technical design and decisions

### Choose a tier

| Tier | Features that decide it | Use here |
| --- | --- | --- |
| Basic | Queues only. Time to live at most 14 days. | Not used. |
| Standard | Adds topics, sessions (ordered groups of messages), transactions and duplicate detection. Shared capacity billed per operation. No private endpoints. | Only with a recorded, approved GR-001 exception. |
| Premium | Dedicated capacity in messaging units. Private endpoints, customer-managed keys and Geo-Replication. | Recommended baseline. |

Sources: [tiers](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-premium-messaging)
and SB-S06.

### Recommended security baseline

This is the repository recommendation, detailed in the
[pattern](../../patterns/integration/servicebus-standard.md) and
[standard](../../standards/service-bus.md). The Premium component sets selected defaults and has offline checks. Live access and operational evidence remain open.

- Use Premium with a private endpoint and private DNS.
- Disable public network access. A namespace is reachable from the internet by
  default by any client with valid credentials
  ([source](https://learn.microsoft.com/en-us/azure/service-bus-messaging/network-security)).
  An approved GR-001 exception that keeps a public path needs default action
  `Deny`, plus at least one IP rule or virtual network rule (Premium only)
  ([source](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-ip-filtering)).
- Turn off local authentication (shared access signature keys) with
  `disableLocalAuth`, after every client uses Microsoft Entra ID. A client that
  cannot needs an approved exception.
- Give senders `Azure Service Bus Data Sender` and receivers
  `Azure Service Bus Data Receiver`, scoped to a queue, topic or subscription
  where possible. Do not give applications `Azure Service Bus Data Owner`
  without an approved exception.
- Require TLS (Transport Layer Security) 1.2 or higher, or your organisation's
  higher baseline.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| SB-DEC-001 | SB-REQ-001 | Recommend a shared broker contract with queue and publish/subscribe candidates. Central ownership aids consistency but introduces shared dependencies. | Recommended, SB-S03. Contract and isolation unapproved. | Platform owner unassigned. |
| SB-DEC-002 | SB-REQ-002 | Recommend the security baseline above, with least-privilege access and documented network paths. GR-001 applies by scope. Standard needs a recorded exception. Isolation adds dependency and cost. | Recommended, SB-S08. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended, not accepted. | Security and network owners unassigned. |
| SB-DEC-003 | SB-REQ-003 | Agree recovery, delivery expectations and responsibility before onboarding. Protection costs and consumer complexity depend on choices. All tiers are zone redundant automatically in regions with availability zones. Regional options need Premium. | Recommended, SB-S09. No recovery design or exercise. | Operations owner unassigned. |
| SB-DEC-004 | SB-REQ-004 | Recommend Premium, forecast demand and allocate shared costs. Premium is billed hourly on the highest messaging units allocated in that hour, so it is a fixed cost even when idle. A second region and separate namespaces can add cost. | Recommended, SB-S09. Prices unverified. No measurements or budget. | Platform and finance owners unassigned. |
| SB-DEC-005 | SB-REQ-005 | Require versioned engineering, control and operational evidence before promotion. | Offline implementation evidence exists. Live verification and acceptance remain open. | Engineering owner unassigned. |

Consequential placement, isolation and recovery choices may need an ADR
(architecture decision record). The
[ADR catalogue](../../standards/decisions/README.md) contains no accepted
integration decision. Exceptions require scope, rationale, risk, compensating
controls, accountable approver, review or expiry and dated approval. None is
evidenced.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared messaging service | SB-REQ-001–004, SB-DEC-001 | Recommended candidate for common governance. Contention, isolation and allocation require assessment. |
| Separately operated messaging services | SB-REQ-002–004, SB-DEC-001 | Candidate for differing trust or ownership needs. More operations and potential cost. No selection. |
| Streaming platform | SB-REQ-001, SB-DEC-001 | Consider [Event Hubs](azure-event-hubs-streaming-platform.md) for a streaming need. Assess message semantics and consumer requirements. Do not assume they are equivalent. |
| Event routing | SB-REQ-001, SB-DEC-001 | Consider [Event Grid](azure-event-grid-platform.md) for notifications of change. |

## Security and threat model

Assets include message content, access credentials, service configuration and
telemetry. Trust boundaries are producer/service, receiver/service,
operator/management and external dependency paths. A formal threat model and
risk acceptance are missing. The security owner is to lead assessment.

| Risk ID | Requirement and control | Recommended mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| SB-TH-001: unauthorised message access or injection | SB-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Restrict identities and paths. Store resource logs with a diagnostic setting. Alert on authentication and authorisation failures. Security, identity, network and operations owners. | Permitted/denied access, path and alert tests missing. | Compromise or misconfiguration. Acceptance and owner unverified. |
| SB-TH-002: message exposure in transit or at rest | SB-REQ-002, GR-002 | Assess classification, encryption, key lifecycle and transport. Data is encrypted at rest with Microsoft-managed keys by default. Security and data owners. | Configuration and endpoint verification missing. | Residual exposure unverified. |
| SB-TH-003: misconfiguration, outage or abusive traffic | SB-REQ-003–005, applicable GR-001 and GR-003 | Change review, capacity and recovery planning. Alert on changes to network access, local authentication, locks and role assignments. Platform and operations owners. | Incident, alert and recovery exercises missing. | Shared-service impact and risk acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| SB-REQ-001–005 | [Standard brokered messaging](../../patterns/integration/servicebus-standard.md) ([index](../../patterns/integration/README.md)): Premium Terraform component | Test the component with the intended network, identities and clients. Other tiers need a separate implementation. Sessions, broker duplicate detection, forwarding, customer-managed keys and geo-replication are outside this component. |

## Well-Architected Framework and evidence

This is a platform design lens, not certification. The
[five-pillar reference](https://learn.microsoft.com/azure/well-architected/pillars)
was opened and checked 2026-12-08. Microsoft's Service Bus guide (SB-S07) gives
recommendations for each pillar. The
[standard](../../standards/service-bus.md#also-advised-by-microsoft) lists the
repository answer and gaps for each. Product behaviour not covered by SB-S03 or
SB-S05–09, or an inline source, needs verification.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | SB-REQ-003, SB-DEC-003 | Recovery and delivery semantics, availability and regional design are unverified for the intended use. Consumers own business recovery. |
| Security | SB-REQ-002, SB-DEC-002 | Isolation, identity and encryption require verification for the intended use and a threat review. Private paths add dependencies and require Premium. |
| Cost Optimization | SB-REQ-004, SB-DEC-004 | Messaging units, replicas and separation affect cost. Prices and allocation unverified. |
| Operational Excellence | SB-REQ-003, 005, SB-DEC-003, 005 | Shared monitoring and change control add coordination. The [runbook](../../runbooks/service-bus-operations.md) is untested. Escalation remains open. |
| Performance Efficiency | SB-REQ-004, SB-DEC-004 | Demand, limits, latency and consumer scaling need representative testing. No benchmark exists. |

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree interface, isolation, access and support. Assess capacity. Name the dead-letter owner. | Supply owner, classification, traffic, semantics and test needs. Validate integration. | Contract, supported clients and acceptance missing. |
| Operations | Monitor dead-letter growth, backlog, entity size, errors, throttling, capacity and cost. Handle incidents, coordinate recovery and provider escalation. | Monitor processing and business failures. Own downstream escalation and recovery. | The [runbook](../../runbooks/service-bus-operations.md) is untested. Thresholds, support hours, targets and recovery evidence remain open. |
| Change and transition | Assess version, dependency and control impact. Communicate, and plan migration and rollback with triggers. Block deletion or replacement of anything holding messages until drained or the loss is accepted. | Test compatibility, message handling and cutover. Agree impact. | Baseline, migration plan and approval missing. If data cannot be reversed, agree forward recovery before change. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, expiry and review. Publish retirement plan. | Accept owned risk and migrate by an agreed date. | No exception, notice period or retirement approved. |
| Offboarding | Revoke access and retire resources only after authorised retention and disposal checks. | Confirm dependencies, data ownership and disposal authorisation. | Process and evidence missing. |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The GR-001 to GR-004 rows under [Deployment and guardrails](#deployment-and-guardrails) describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify sender and receiver identities, data grants and credentials. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify security logs, message replay and independent authoritative copies. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify SDK support, reviewed entity changes and namespace drift. |

The [service control inventory](../../../infra/policy-as-code/ServiceBus.md) maps GR-004 local-authentication-off coverage.
Count that setting once alongside GR-002. Effective grants and key rejection remain unproved.

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

The [single-service root](../../../infra/terraform/examples/service-bus/README.md)
calls the [Premium namespace module](../../../infra/terraform/modules/integration/service-bus/README.md).
It creates a private endpoint, diagnostic setting and alerts. Supply the
subnet, private DNS zone, workspace, action group and client identities.
Queues, topics, subscriptions and role assignments are created from inputs.
Set up a remote state backend before deployment. Inspect any plan that
replaces an entity and drain retained messages before an approved replacement.

The [guardrail inventory](../../../infra/policy-as-code/ServiceBus.md) maps
Checkov, OPA and Azure Policy to four partial repository guardrails (GR-001 to GR-004).

| Guardrail | What the offline checks cover | What to verify in Azure |
| --- | --- | --- |
| GR-001 | Public network access on the namespace and its network rule set | Private endpoint approval, DNS and an authorised private send and receive |
| GR-002 | Minimum TLS, disabled local authentication and shared access rules | Effective client identity, role scope and refused operations |
| GR-003 | Required tag keys on the namespace and private endpoint | Approved values and cost allocation |
| GR-004 | Disabled local authentication (`SB-STD-004`, counted once alongside GR-002) | Effective Microsoft Entra identity grants and refused shared-key requests |

Module tests use mock providers. The policy tests use synthetic plans. Azure
Policy aliases and assignments, client delivery, alert routing and recovery
still need evidence in the target environment.

## Promotion gates and acceptance

Recommended gates require agreement with the repository owner. All remain open.

| Gate | Required evidence | Accountable review and outcome |
| --- | --- | --- |
| Design review | Scope, sources, requirements, contract and open items reviewed. | Platform architect and service owner. Unverified. |
| Architecture approval | Design, trade-offs, threat model and exceptions accepted. | Architecture, security, engineering and operations each review separately. No acceptance evidenced. |
| Deployable | Versioned component, entrypoint, controls, tests, dependencies and runbooks reviewed. | Engineering, security and operations separately. No acceptance evidenced. |
| Environment deployment and operational acceptance | Separate authorisation, live configuration, assignment, connectivity and recovery evidence for the intended environment. | Environment owner, security and operations separately. No authorisation or acceptance evidenced. |

Architecture approval does not require a live deployment and does not prove
deployability. Deployability does not prove deployment or operational
acceptance.

## Validation checklist

### Minimum checks after setup

None has been run. Run them in an authorised non-production environment.

| Check | Expected result |
| --- | --- |
| Send and receive from the client network | The message arrives and the receiver completes it. |
| Receiver loses its PeekLock after committing the change | The redelivery produces one business outcome. Capture both deliveries and the final settlement. |
| Sender tries to receive, and receiver tries to send | Both are refused. |
| Request with a shared access key | It fails. |
| Expire a short-lived message on a queue or subscription with dead-lettering on expiry enabled. Receive from the entity to trigger expiry evaluation. | The message reaches that entity's dead-letter queue. With a dead-letter alert configured, cross its threshold and verify notification at the action group. |
| Request from outside the private network | It is refused at the application layer. A DNS lookup or TCP connection can still succeed, so neither proves the block ([source](https://learn.microsoft.com/en-us/azure/service-bus-messaging/private-link-service)). |
| Name lookup from the client network | It returns the private IP address. |
| Denied request and configuration change | Both reach the log destination and raise alerts. |

### Design review checklist

On 2026-12-08 the author compared the design's relative link targets with the
repository file inventory and inspected the template headings and pillar
coverage. Review findings were applied the same day and the repository link
checker was run. No tests were run. The working-tree revision is unverified.
SB-S03, SB-S05, SB-S06 and the five-pillar URL were opened and checked
2026-12-08, as were the pages in SB-S08 and SB-S09. No Azure operations or review
acceptance are evidenced.

- [ ] Agree sourced needs, criteria, contract, owners and traceability.
- [ ] Verify product support, interfaces, limits and region against Microsoft
  Learn. Request evidence-verifier review for uncertain claims.
- [ ] Review threats, controls, exceptions and residual risk.
- [ ] Validate WAF (Well-Architected Framework) trade-offs, patterns,
  deployment and guardrail lifecycle.
- [ ] Agree onboarding, migration, rollback, recovery and offboarding.
- [ ] Obtain separate architecture, security, engineering and operations reviews.

## Open items

| ID | Related IDs | Gap and action | Owner | Evidence and status |
| --- | --- | --- | --- | --- |
| SB-OPEN-001 | SB-REQ-001–005 | Agree requirements, service contract, owners, regions, baseline, targets and decision rights. | Service and repository owners | Owner agreement missing. Open. |
| SB-OPEN-002 | SB-DEC-001–004 | Verify service-specific semantics, identity, connectivity, tier, availability, limits and recovery against primary sources for intended use. Request evidence-verifier review. | Platform architect and evidence-verifier | Sources for some behaviour and independent review missing. Open. |
| SB-OPEN-003 | SB-REQ-002, SB-TH-001–003 | Complete threat model, flow validation, controls and risk acceptance. | Security, network and policy owners | Assessment and tests missing. Open. |
| SB-OPEN-004 | SB-REQ-001–005 | Validate the existing root, state backend and controls in a target environment. Exercise the operational plan. Coordinate cross-area work with repository owner. | Engineering and operations owners | Evidence missing. Open. |
| SB-OPEN-005 | SB-REQ-005 | Confirm deployment placement and record independent review of the settlement and deployment views. | Architecture and repository owners | Settlement view available. Deployment view and approvals pending. |

## Related artefacts and sources

- [Service Bus pattern](../../patterns/integration/servicebus-standard.md),
  with its Premium Terraform implementation, and [Service Bus standard](../../standards/service-bus.md).
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md).
  Its detailed product claims require independent source verification.
- [Identity platform design](../security/platform-identity-access.md),
  [private connectivity design](../networking/private-service-connectivity-platform.md)
  and [monitoring design](../management/azure-monitor-platform.md): recommended dependencies.
- [Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-service-bus).
- No repository Service Bus service guide or workload composition identified.
  Microsoft's Well-Architected service guide above does not replace one.
  SB-S03, SB-S05, SB-S06 and the five-pillar reference were opened and checked
  2026-12-08.
