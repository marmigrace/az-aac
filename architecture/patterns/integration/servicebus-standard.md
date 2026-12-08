---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Standard brokered messaging with Azure Service Bus

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance only, no Terraform yet; no policy-as-code or tests exist |
| Version | 0.1 |
| Domain | Integration |
| Owner | Integration platform owner (recommended role; not appointed) |
| Last reviewed | Unverified; written 2026-12-08 from a facts file, sources not opened by the author. Review findings applied 2026-12-08 |

"Standard" in the pattern name means the default way to do this. It does not
mean the Service Bus Standard tier. **This pattern recommends the Premium
tier**, because
[private endpoints need Premium](https://learn.microsoft.com/azure/service-bus-messaging/private-link-service).

## Purpose and selection

Provide brokered messaging between applications:
[queues for point-to-point messaging, and topics with subscriptions for publish and subscribe](https://learn.microsoft.com/azure/reliability/reliability-service-bus).
It does not include message schemas, processing logic or business recovery.
Service choice is in the
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md);
platform context is in the
[Service Bus messaging platform reference architecture](../../reference-architectures/integration/azure-service-bus-messaging-platform.md).

| Requirement and source | Recommended decision | Alternative or trade-off |
| --- | --- | --- |
| Private access, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Premium with a private endpoint and public network access disabled | Standard needs a recorded GR-001 exception. |
| Identity, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Microsoft Entra ID only; turn shared access keys off | Clients that can only use keys need an approved exception. |
| No silent message loss; design recommendation | Dead-letter on expiry, settle after processing, and check that every topic message has a matching subscription | Needs an owner for the dead-letter queue. |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Its four tag keys on taggable resources | Operators supply approved values. |

### Tier choice

| Tier | What the sources say | Use in this pattern |
| --- | --- | --- |
| Basic | [Queues only](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-premium-messaging) | Not used |
| Standard | [Adds topics, sessions, transactions and duplicate detection, on shared capacity billed per operation](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-premium-messaging); Microsoft describes it as suited to [development, test or low throughput work that is not sensitive to throttling](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-performance-improvements) | Exception variant only |
| Premium | [Dedicated messaging units](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-premium-messaging); Microsoft describes it as suited to [production where predictable latency and throughput are required](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-performance-improvements) | Recommended baseline |

### When to use

Use it where one application hands work or notifications to others through a
broker, and receivers can tolerate repeats.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| Receivers cannot tolerate duplicates | [Delivery is at least once](https://learn.microsoft.com/azure/reliability/reliability-service-bus) | Make the receiver idempotent first |
| Total ordering across a partitioned entity | [Ordering is guaranteed only within one partition](https://learn.microsoft.com/azure/reliability/reliability-service-bus) | [Use sessions](https://learn.microsoft.com/azure/service-bus-messaging/message-sessions) where messages must be processed in order; not partitioning alone is not enough |
| High-volume event streaming | Assess as a streaming need; design recommendation | [Private event streaming](private-event-hubs.md) |
| Distributing discrete events to many handlers | Assess as an eventing need; design recommendation | [Event Grid distribution](event-grid-event-distribution.md) |
| A store of record for messages | [No backup or restore for message data](https://learn.microsoft.com/azure/reliability/reliability-service-bus) | Keep the authoritative copy in a data store |

### Use cases

Illustrative, none tested:

- An order service queues work for a fulfilment worker.
- A change in one system is published to a topic that several systems subscribe to.

## Data loss and irreversible choices

Settle these before creating a namespace or entity.

### Message loss

- [Expired messages are dropped unless dead-lettering on expiry is enabled](https://learn.microsoft.com/azure/service-bus-messaging/message-expiration).
- [A `CanNotDelete` lock does not stop `AutoDeleteOnIdle` from deleting an entity](https://learn.microsoft.com/azure/service-bus-messaging/message-expiration).
  Recommended: leave `AutoDeleteOnIdle` off, and also put a `CanNotDelete` lock
  on the namespace.
- [`ReceiveAndDelete` mode risks losing messages](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-performance-improvements).
- [Service Bus has no backup or restore for message data](https://learn.microsoft.com/azure/reliability/reliability-service-bus).
- [A forced Geo-Replication promotion can lose data or metadata that is not replicated](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-geo-replication).
- Unverified: a message sent to a topic with no matching subscription may be
  discarded. Until checked, assume it is. Add a catch-all subscription or a
  deployment test that proves each message type matches a subscription.
- Unverified: a full queue or topic may reject sends, and dead-lettered messages
  may count towards its size. Alert on entity size.
- Whether a deleted namespace or entity can be recovered is unverified. Treat
  deletion as permanent.

### Guard against destructive change

Design recommendations:

- Keep the namespace, entities and role assignments in code.
- Review every plan. Block replacement or deletion of a namespace or entity that
  holds messages until it is drained or the loss is accepted.
- Exercise a rebuild, including how producers replay from the system of record.

### Choices that are hard or impossible to change

- [Premium partition count is set at namespace creation and cannot change](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-quotas).
  The number of messaging units must be a multiple of the partition count, so
  the partition count also sets the lowest number of billed messaging units.
  Recommended default: do not partition unless throughput or the higher SLA
  needs it. Get capacity and budget approval before creation. The allowed
  partition counts, and any limit partitioning places on either multiregion
  feature or on migration, are unverified.
- Unverified: duplicate detection and sessions may be fixed when an entity is
  created. Decide both before creating it.
- [Customer-managed keys can be enabled only on a new or empty namespace](https://learn.microsoft.com/azure/service-bus-messaging/configure-customer-managed-key).
  [Revoking the key makes the namespace inoperable](https://learn.microsoft.com/azure/service-bus-messaging/configure-customer-managed-key).
- Moving from Standard to Premium: the
  [migration tool does not support downgrading](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-migrate-standard-premium)
  and [does not copy message data](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-migrate-standard-premium).
  Plan to drain the old namespace.

### Retirements

[The `WindowsAzure.ServiceBus`, `Microsoft.Azure.ServiceBus` and `com.microsoft.azure.servicebus` libraries](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-performance-improvements)
and [the SBMP protocol](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-performance-improvements)
were retired on 30 September 2026. Use AMQP and a current library. Other
retirement notices have not been checked.

## Logical diagram

**Standard brokered messaging, logical view.** Maturity: guidance; not
deployed. Version 0.1, 2026-12-08; owner as above.
[Source](../../diagrams/servicebus-standard-logical.mmd). Not rendered or
visually inspected.

```mermaid
flowchart LR
  producer["External: producer application"]
  receiver["External: receiver application"]
  identity["External: managed identities and role assignments"]
  dns["External: private DNS zone privatelink.servicebus.windows.net"]
  subgraph vnet["Consumer private network"]
    endpoint["Not in code: private endpoint"]
  end
  subgraph service["Azure Service Bus"]
    namespace["Not in code: Premium namespace, public access disabled"]
    entities["Not in code: queues, topics, subscriptions and dead-letter queues"]
  end
  monitor["External: Azure Monitor and log destination"]
  producer -->|"send, AMQP over TLS"| endpoint
  receiver -->|"receive and settle, AMQP over TLS"| endpoint
  endpoint -->|"Private Link"| namespace
  namespace -->|"holds"| entities
  producer -.->|"resolve name"| dns
  receiver -.->|"resolve name"| dns
  producer -.->|"use identity"| identity
  receiver -.->|"use identity"| identity
  namespace -->|"metrics and routed resource logs"| monitor
  classDef notincode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class endpoint,namespace,entities notincode
  class producer,receiver,identity,dns,monitor external
```

Legend: "Not in code" is within the recommended component and is not in source.
"External" is supplied by someone else. Subgraphs mark trust boundaries. The
diagram shows the single-region baseline only.

Text description: producers and receivers resolve the namespace through private
DNS and connect through a private endpoint to a Premium namespace that holds
queues, topics, subscriptions and dead-letter queues. Identities, DNS and the
log destination are external.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Namespace | Service Bus Premium | Hosts messaging entities | Required | Integration platform |
| Entities | Queues, or topics with subscriptions | Hold and route messages | Required | Integration platform and consumer |
| Private endpoint and DNS | Private Link | Private client path | Required where GR-001 applies | Network owner |
| Diagnostic setting | Azure Monitor | Stores resource logs | Required by this pattern | Operations owner |
| Second region | Geo-Replication or Geo-Disaster Recovery, with its own private path | Regional continuity | Optional | Service and network owners |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| Producer | Queue or topic | Send | AMQP over TLS; `Azure Service Bus Data Sender` |
| Receiver | Queue or subscription | Receive and settle | AMQP over TLS; `Azure Service Bus Data Receiver` |
| Operator | Namespace | Configure | Management plane; roles not designed |

## Assumptions, dependencies and constraints

- [A namespace is reachable from the internet by default](https://learn.microsoft.com/azure/service-bus-messaging/network-security),
  subject to authentication and authorisation.
- [Virtual network service endpoints are also Premium only](https://learn.microsoft.com/azure/service-bus-messaging/network-security).
- [Private clients must resolve the namespace through `privatelink.servicebus.windows.net`](https://learn.microsoft.com/azure/service-bus-messaging/private-link-service).
  Endpoint and DNS behaviour, including its warnings, is in the
  [Private Link pattern](../networking/privatelink-standard.md).
- [With public access disabled, blocking happens at the application layer, not the TCP layer](https://learn.microsoft.com/azure/service-bus-messaging/private-link-service).
  A DNS or TCP test alone does not prove the block.
- [Private endpoints can stop other Azure services reaching the namespace](https://learn.microsoft.com/azure/service-bus-messaging/private-link-service).
  List those services and decide on trusted service access before cutover.
- [Standard and Basic messages are limited to 256 KB; a Premium single message can be up to 100 MB over AMQP](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-quotas).
- [A queue or topic cannot exceed 80 GB](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-quotas).
- [A namespace allows 5,000 concurrent AMQP connections; further requests are rejected](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-quotas).
- Region, Premium capacity and Geo-Replication availability are unverified.

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Private endpoint subnet and DNS | Network owner | Test resolution and access from each client network. |
| Producer and receiver identities | Identity and workload owners | Scope each role as narrowly as the workload allows. |
| Log destination | Operations owner | Retention and access are inputs. |
| Key Vault, only with customer-managed keys | Security owner | [Soft delete and purge protection are required](https://learn.microsoft.com/azure/service-bus-messaging/configure-customer-managed-key). |
| Idempotent processing and replay | Workload owner | Test with repeated and dead-lettered messages. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Guidance only, no Terraform yet |
| Terraform component | Gap; no Service Bus module exists |
| Version or revision | Gap: no code |
| Preconfigured baseline | Recommended, not in code: Premium; not partitioned unless needed; private endpoint; public network access disabled; local authentication disabled; minimum TLS 1.2 or the organisation's higher baseline; dead-lettering on expiry; `AutoDeleteOnIdle` off; `CanNotDelete` lock; diagnostic setting; GR-003 tags |

The namespace type is `Microsoft.ServiceBus/namespaces`, which
[Terraform can create with AzAPI](https://learn.microsoft.com/azure/templates/microsoft.servicebus/namespaces).
[An Azure Verified Module exists](https://learn.microsoft.com/azure/templates/microsoft.servicebus/namespaces).
Its version and the resource types it creates have not been checked. Check
both before writing policy controls.
[Public network access is enabled by default](https://learn.microsoft.com/azure/templates/microsoft.servicebus/namespaces),
so the component must set it.

### Deployment entrypoint

Gap for every field: root configuration or deployment mechanism, Terragrunt
orchestration, prerequisites, state and migration, deployment steps and
verification evidence. Nothing has been run. Parameter types, defaults and
validation below are not designed.

| Parameter | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| Name, location, resource group, tags | Required | Not designed | Placement and cost allocation |
| Messaging units | No value chosen | [1, 2, 4, 8 or 16](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-premium-messaging); a multiple of the partition count | Measured load and budget |
| Partition count | Recommended: not partitioned | Fixed at creation; allowed values unverified | Throughput, availability and ordering needs; capacity and budget approval |
| Entities | Required | Queue, or topic and subscriptions | Consumer contract, including sessions and duplicate detection |
| Time to live, delivery count, lock duration | No value chosen | Not checked | Set from measured processing and recovery time |
| Private endpoint subnet and DNS zone | Required, in each region used | Existing resources | GR-001 |
| Replication mode, Geo-Replication only | No value chosen | Synchronous or asynchronous | Loss tolerance and, if asynchronous, maximum lag |
| Customer-managed key | Off unless required | New or empty namespace only | A documented obligation, per GR-002 |

No outputs exist in code. A change to the baseline above needs architecture review.

## Implementation variants

[All tiers support zone redundancy, which is automatic at no extra cost in supported regions](https://learn.microsoft.com/azure/reliability/reliability-service-bus).
[A zone failure causes no data loss because messages are replicated synchronously before acknowledgement](https://learn.microsoft.com/azure/reliability/reliability-service-bus).
Do not write a policy that relies on `zoneRedundant`:
[the property is deprecated and can read `false` when zone redundancy is on](https://learn.microsoft.com/azure/reliability/reliability-service-bus).

[Both built-in multiregion features need Premium](https://learn.microsoft.com/azure/reliability/reliability-service-bus),
and [Microsoft never starts failover or promotion for you](https://learn.microsoft.com/azure/reliability/reliability-service-bus).

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Baseline: Premium, one region | Regional outage is tolerable | Zone redundant in supported regions; no regional recovery | Guidance only |
| Premium with Geo-Replication | Message data must be replicated to a second region; see replication mode below | [One secondary region](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-geo-replication); operator promotes | Guidance only; see trade-offs below |
| Premium with metadata Geo-Disaster Recovery | Configuration continuity is enough | [Messages are not replicated](https://learn.microsoft.com/azure/reliability/reliability-service-bus); operator fails over | Guidance only |
| Standard exception | Development or test that tolerates throttling | Zone redundant in supported regions | Needs a GR-001 exception; not for private-only workloads |

Geo-Replication trade-offs:

- [It cannot be combined with Geo-Disaster Recovery](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-geo-replication).
- [Large messages are not supported yet, and failover resets auto-delete on idle timers](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-geo-replication).
- [A forced promotion can lose data](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-geo-replication).
- [Synchronous replication makes writes fail if the secondary region cannot accept them](https://learn.microsoft.com/azure/reliability/reliability-service-bus).
- [Asynchronous replication throttles the primary when lag passes the configured maximum](https://learn.microsoft.com/azure/reliability/reliability-service-bus).
- Replication mode: where no acknowledged message may be lost, choose
  synchronous (design recommendation; that it prevents all loss at promotion is
  unverified). Choose asynchronous only with a maximum lag and a loss tolerance
  that the organisation supplies.
- [Create a private endpoint in each region's virtual network](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-geo-replication).
- [Use one `privatelink.servicebus.windows.net` private DNS zone per region, linked to that region's virtual network only](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-geo-replication).
  This is an exception to a shared central zone, as the
  [Private Link pattern](../networking/privatelink-standard.md) DNS design would
  otherwise allow. Agree it with the DNS owner.

With metadata Geo-Disaster Recovery,
[role assignments on primary entities are not copied to the secondary](https://learn.microsoft.com/azure/reliability/reliability-service-bus).
Assign them in both regions and test.

**Network design for both multiregion variants** (design recommendation). Build
and test the secondary region's network path, private endpoint and DNS records
before relying on failover, and include them in the variant's cost. Write down
the name clients use before and after: the replicated namespace name for
Geo-Replication, or the alias for Geo-Disaster Recovery. How each name resolves
through private endpoints after promotion or failover is unverified. The
Geo-Disaster Recovery DNS design is a gap.

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | [The availability SLA is higher for a Premium, partitioned namespace in a region with availability zones](https://learn.microsoft.com/azure/reliability/reliability-service-bus). Partitioning limits ordering to each partition; [first-in, first-out processing needs sessions](https://learn.microsoft.com/azure/service-bus-messaging/message-sessions). SLA percentages are unverified. |
| Security | [Set `disableLocalAuth` to `true`](https://learn.microsoft.com/azure/service-bus-messaging/disable-local-authentication) so only Entra ID is used. |
| Cost Optimization | [Premium is billed hourly on the highest messaging units allocated in the hour](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-premium-messaging). [Geo-Replication charges messaging units in every replica](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-geo-replication), plus replicated data. Prices are unverified. |
| Operational Excellence | [Platform metrics are collected automatically](https://learn.microsoft.com/azure/service-bus-messaging/monitor-service-bus); [resource logs are not stored without a diagnostic setting](https://learn.microsoft.com/azure/service-bus-messaging/monitor-service-bus). |
| Performance Efficiency | [Microsoft advises scaling up above 60 per cent memory use on Premium](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-premium-messaging). Load test before choosing units. |
| Identity | Separate [Data Sender, Data Receiver and Data Owner roles](https://learn.microsoft.com/azure/service-bus-messaging/disable-local-authentication); keep Data Owner for administration. |
| Network | Private endpoint by default; check trusted service needs. |
| Data | [Premium data is encrypted at rest with Microsoft-managed keys](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-premium-messaging). [Customer-managed keys are an option](https://learn.microsoft.com/azure/service-bus-messaging/configure-customer-managed-key); the tier they need is unverified. [Namespaces accept TLS 1.2 and above, and a higher minimum can be set](https://learn.microsoft.com/azure/service-bus-messaging/transport-layer-security-enforce-minimum-version). |
| Operations | [The dead-letter queue is never cleaned up automatically](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-dead-letter-queues). Name its owner. |

## Security and threat model

Assets are message data (including dead-lettered messages), identities and role
assignments, namespace configuration and availability. No formal threat model or
risk acceptance exists. Owners are recommended roles, not appointed.

| Risk | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- |
| SBS-RISK-001: leaked shared access key | Turn local authentication off; security owner. | A key request fails. Anyone who can change configuration may turn it back on. |
| SBS-RISK-002: over-broad data or management roles | Sender and Receiver roles at the narrowest scope; limit Data Owner and management write access; identity owner. | Test denials. Management roles are not designed. |
| SBS-RISK-003: public exposure or service bypass | Private endpoint, public access disabled, and a recorded decision on trusted service access; network and security owners. | Public request refused. Any allowed trusted service remains a path. |
| SBS-RISK-004: sensitive data left in the dead-letter queue | Limit who can read it; set a review and removal period; data owner. | Test access. Data stays until completed. |
| SBS-RISK-005: destructive configuration change | Lock, plan review and alerts on configuration changes; integration platform. | Test a blocked deletion. A privileged identity can remove the lock. |
| SBS-RISK-006: flooding or quota exhaustion | Limit senders; alert on size, connections and throttling; integration platform. | Load test. A valid sender can still fill an entity. |

## Requirement inheritance

This pattern does not yet record how it meets each line of a resource
standard. This is a gap. The table in Purpose and selection lists recommended
needs, not registered requirements.

## Guardrail lifecycle mapping

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md): private endpoint, public access disabled | Missing | Policy and tests missing | No repository definition or assignment | Gap; network and policy owners |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): TLS minimum and Entra ID only | Missing | Policy and tests missing | No repository definition or assignment; [a built-in definition flags local authentication](https://learn.microsoft.com/azure/service-bus-messaging/disable-local-authentication), not assigned | Gap; security and policy owners |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): four required tags | Missing | Policy and tests missing | No repository definition or assignment | Gap; governance and policy owners |

No check runs at any stage. Runtime compliance, drift monitoring and exception
handling are not set up; follow each guardrail's exception rules.

## Tests and validation

| Requirement or control | Recommended test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Private path | Private send and receive work; a public request is refused at the application layer | Not run | Network owner |
| Local authentication off | A shared access key request fails | Not run | Security owner |
| Least privilege | A sender cannot receive; a receiver cannot send | Not run | Security owner |
| Expiry and poison messages | Messages reach the dead-letter queue and raise an alert | Not run | Integration platform |
| Topic routing, if topics are used | Every message type reaches a subscription | Not run | Integration platform |
| Duplicates | Repeated delivery gives one business outcome | Not run | Workload owner |
| Logging | Denied requests and configuration changes reach the log destination and raise alerts | Not run | Operations owner |
| Rebuild | Namespace, entities and roles are recreated from code; producers replay | Not run | Operations owner |
| Regional recovery, if selected | Exercise promotion or failover, roles, and client reconnection by the agreed name through the private path | Not run | Operations owner |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | Gap; no controls | Policy engineer |

### Reviews needed before relying on this pattern

| Reviewer role | Question to answer | Status |
| --- | --- | --- |
| Evidence verifier | Does each cited page support the statement made? | Not done |
| Design reviewer, independent of the author | Do the choices and trade-offs hold? | Not done |
| Security and network owners | Are access, network and key choices acceptable? | Not done |
| Operations owner | Can monitoring, dead-letter handling and recovery be run? | Not done |
| Workload consumer | Can the application meet the delivery and size constraints? | Not done |

## Operations

Thresholds are operator inputs and are not designed, apart from the memory
guidance above.

- Alert on dead-letter growth, active message backlog or age, entity size
  against its quota, memory and CPU use, throttling, server errors and
  connection count. With Geo-Replication, also alert on replication lag.
- Collect operational, runtime audit and network connection logs. Category
  names and the tiers that offer them are unverified.
- Alert on authentication and authorisation failures, and on changes to local
  authentication, network access, locks and role assignments.
- Name who scales messaging units, and whether by hand or automatically
  (automatic scaling support is unverified). Stay on a multiple of the partition
  count.
- Name an owner to review, replay and complete dead-lettered messages.
- Single region: recover by rebuilding from code and replaying from the system
  of record. Messages held only in a lost namespace are lost.
- Decide who may promote or fail over, and on what evidence.
- Review exceptions, retirements and quotas at each review date.

No runbook exists (gap).

## Known limitations

- No component, entrypoint, controls or tests.
- Prices, SLA percentages and regional availability are unverified.
- Retirement dates for older TLS versions on Service Bus are unverified.
- Management-plane roles, alert thresholds and entity defaults are not designed.
- Geo-Disaster Recovery private DNS and name resolution are not designed.

## Related artefacts and sources

- [Private Link pattern](../networking/privatelink-standard.md): private
  endpoint and DNS behaviour that this pattern depends on.
- [Service Bus messaging platform reference architecture](../../reference-architectures/integration/azure-service-bus-messaging-platform.md)
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (Recommended)
- [Facts file](../../../sources/claims/servicebus-standard.yaml): quoted
  evidence for the Microsoft Learn links above. The author did not open the
  pages, and nothing was verified in a deployment.
