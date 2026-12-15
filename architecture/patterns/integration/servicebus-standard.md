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
| Maturity | Premium Terraform component with offline tests. Direct apply and destroy only, 2026-12-15 |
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
| Receivers cannot tolerate duplicates | With PeekLock, an expired lock or uncertain completion can result in redelivery. [Receive modes and settlement](https://learn.microsoft.com/azure/service-bus-messaging/message-transfers-locks-settlement) | Make the receiver idempotent first |
| Total ordering across a partitioned entity | [Ordering is guaranteed only within one partition](https://learn.microsoft.com/azure/reliability/reliability-service-bus) | [Use sessions](https://learn.microsoft.com/azure/service-bus-messaging/message-sessions) where messages must be processed in order; partitioning alone does not provide ordered processing |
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
deployed. [Editable Mermaid source](../../diagrams/servicebus-standard-logical.mmd).

```mermaid
flowchart LR
  producer["External: producer application"]
  receiver["External: receiver application"]
  identity["External: workload identities"]
  dns["External: private DNS zone privatelink.servicebus.windows.net"]
  subgraph vnet["Consumer private network"]
    endpoint["Module: private endpoint"]
  end
  subgraph service["Azure Service Bus"]
    namespace["Module: private Premium namespace"]
    entities["From inputs: queues, topics and subscriptions"]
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
  classDef module stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class endpoint,namespace,entities module
  class producer,receiver,identity,dns,monitor external
```

The module configures the namespace and endpoint. Supply the identities and resources marked external. Messaging entities and data-role assignments are optional module inputs.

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
| Implementation status | [Service Bus module](../../../infra/terraform/modules/integration/service-bus/README.md), with mock-provider tests |
| Upstream module | Azure Verified Module `Azure/avm-res-servicebus-namespace/azurerm` 0.5.0 |
| Baseline | Premium, private endpoint, public access off, local authentication off, minimum TLS 1.2, diagnostic setting, alerts and a namespace deletion lock by default |

### Deployment entrypoint

Use the [single-service example](../../../infra/terraform/examples/service-bus/README.md).
Supply placement, tags, messaging units, an existing subnet and private DNS
zone, workspace, action group and alert thresholds. Configure an approved
remote backend before deployment.

Queues, topics and role assignments default to empty collections. Specify
`dead_lettering_on_message_expiration = true` on each queue or subscription
that must retain expired messages. The module defaults it to false. Confirm
the setting with a short-lived test message. Auto-delete on idle is omitted.
The root returns the namespace ID and name, and maps of queue and topic IDs.
Sessions, partition choices, customer-managed keys and regional replication
need a separate design before use with this component.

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

Apply the [Service Bus standard](../../standards/service-bus.md). Verify the namespace, endpoint, entities and alerts separately.
The [operating procedure](../../runbooks/service-bus-operations.md) gives the live checks.
A test of an exception path does not authorise its use.

| ID | Disposition | Evidence and follow-up |
| --- | --- | --- |
| SB-STD-001 | Inherited | [`SB_STD_001_premium_tier`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 001. |
| SB-STD-002 | Inherited | [`SB_STD_002_public_access_off`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 002. |
| SB-STD-003 | Inherited | [`SB_STD_003_private_endpoint_with_private_dns`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 003. |
| SB-STD-004 | Inherited | [`SB_STD_004_local_authentication_off`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 004. |
| SB-STD-005 | Inherited | [`SB_STD_005_only_sender_and_receiver_roles`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 005. |
| SB-STD-006 | Inherited | [`SB_STD_006_minimum_tls_1_2`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 006. |
| SB-STD-007 | Inherited | [`SB_STD_007_namespace_in_the_supplied_region`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). The test checks the supplied location. The owner must confirm zone support before use. |
| SB-STD-008 | Inherited | [`SB_STD_008_logs_sent_to_log_analytics`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 008. |
| SB-STD-009 | Inherited | [`SB_STD_009_alerts_with_action_group`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 009. |
| SB-STD-010 | Inherited | [`SB_STD_010_can_not_delete_lock`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 010. |
| SB-STD-011 | Inherited | [`SB_STD_011_namespace_and_private_endpoint_tagged`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 011. |
| SB-STD-012 | Inherited | [`SB_STD_012_auto_delete_on_idle_left_off`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl). Confirm the live result in check 012. |
| SB-STD-013 | Inherited | The module turns the bypass off by default. Test [`SB_STD_002_trusted_service_bypass_off`](../../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl) carries the version 1 ID. Keep it off without an approved exception. |
| SB-STD-014 | Inherited | The module attaches your private DNS zone to the endpoint in a zone group. The network owner creates the zone and its links, and checks resolution. |
| SB-STD-015 | Not applicable | The module turns local authentication off with no input and creates no shared access policy. |
| SB-STD-016 | Inherited | The module takes roles at namespace, queue or topic scope only. The identity owner checks assignments made outside it. |
| SB-STD-017 | Inherited | You supply `role_assignments` on a queue or topic. The module offers no subscription scope. |
| SB-STD-018 | Inherited | The module sends `RuntimeAuditLogs` to your Log Analytics workspace. |
| SB-STD-019 | Inherited | The module creates CPU and memory alerts. The thresholds are yours. |
| SB-STD-020 | Not applicable | This component sets up no Geo-Replication. A design that adds it must meet this. |
| SB-STD-021 | Inherited | The module sends each of its alerts to your action group. The operations owner checks that it reaches a responder. |
| SB-STD-022 | Inherited | The module puts your `tags` on the private endpoint. |
| SB-STD-023 | Not applicable | The module turns public network access off and has no input that opens a public path. A design that opens one must set this. |
| SB-STD-024 | Not applicable | The module turns public network access off and passes no IP or virtual network rule. A design that opens a public path must add one. |
| SB-STD-025 | Not followed | The module has no customer-managed key input. Where an obligation requires one, the security owner needs a separate design. |
| SB-STD-026 | Not applicable | This component sets no customer-managed key, so it uses no key vault. A design that adds a key must meet this. |
| SB-STD-027 | Inherited | The module has no Geo-Replication input. Where message data must survive a region failure, design the variant above separately. |
| SB-STD-028 | Not followed | This pattern supplies no regional recovery runbook. With a regional recovery requirement, the service owner writes one. |
| SB-STD-029 | Inherited | Where a regional recovery requirement exists, the operations owner rehearses promotion. No rehearsal is recorded. |
| SB-STD-030 | Inherited | The operations owner creates the Service Health alert. The module creates none. |
| SB-STD-031 | Not followed | The module sends only `OperationalLogs` and `RuntimeAuditLogs`. The operations owner can add `DiagnosticErrorLogs` separately. |
| SB-STD-032 | Inherited | Where the organisation runs a SIEM, the security owner connects the workspace to it. The module does not. |
| SB-STD-033 | Not applicable | The module leaves auto-delete on idle unset and offers no input. A design with an exception must add this alert. |
| SB-STD-034 | Inherited | The integration service owner names who clears each dead-letter queue. No owner is appointed here. |
| SB-STD-035 | Inherited | The module defaults `dead_lettering_on_message_expiration` to false. Set it to true where a lost expired message has a cost. |
| SB-STD-036 | Inherited | The integration service owner removes unused entities. |
| SB-STD-037 | Inherited | Keep your module inputs in version control. The module does not define subscription filters. |
| SB-STD-038 | Inherited | The platform owner assigns the built-in definitions. This pattern assigns none. |
| SB-STD-039 | Inherited | The cost owner sets budget alerts. The module creates none. |
| SB-STD-040 | Not applicable | The module turns local authentication off, so it creates no keys to rotate. |

## Guardrail lifecycle mapping

The [Service Bus control inventory](../../../infra/policy-as-code/ServiceBus.md)
maps GR-001 to public access, GR-002 to TLS and local authentication, GR-003 to
tag keys, and GR-004 to disabled local authentication (`SB-STD-004`). Count the
local authentication setting once across GR-002 and GR-004. Checkov and OPA use
synthetic plans. Verify the Azure
Policy aliases, assignments, effective network paths and client permissions
before recording live enforcement.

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
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | Offline checks exist. Verify aliases and assignment effects in Azure | Policy engineer |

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

Use the [operating procedure](../../runbooks/service-bus-operations.md) to diagnose backlog and replay dead letters. Rehearsal remains outstanding.

## Known limitations

- No recorded Azure test of this Service Bus component.
- Prices, SLA percentages and regional availability are unverified.
- Retirement dates for older TLS versions on Service Bus are unverified.
- Management-plane roles and workload-specific alert thresholds still need a decision.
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
