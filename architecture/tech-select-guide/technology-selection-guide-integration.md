---
type: selection-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Technology Selection Guide - Integration

## 1. Business Context

### 1.1 Drivers & Objectives

Select an integration service by interaction pattern, delivery semantics, and operational requirements.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| API Management, Logic Apps Standard, Service Bus, Event Grid, Event Hubs and Data Factory | Integration code that runs on Functions or App Service, which the Compute guide covers |
| | Detailed design for a chosen technology is covered by its Reference Architecture ([API Management](../reference-architectures/integration/azure-api-management-platform.md), [workflow and data movement](../reference-architectures/integration/azure-workflow-data-movement-platform.md), [Service Bus](../reference-architectures/integration/azure-service-bus-messaging-platform.md), [Event Grid](../reference-architectures/integration/azure-event-grid-platform.md), [Event Hubs](../reference-architectures/integration/azure-event-hubs-streaming-platform.md), and exception candidate [API Center](../reference-architectures/integration/azure-api-center-platform.md)) and patterns. |

## 2. Selection Guidance

### 2.1 Selection Principles

Integration is chosen by what has to move: an API call, a workflow, a message, an event, a stream or a bulk load of data.

A solution can use several services, each for its own need. Service Bus can carry orders while Event Grid reacts to them and Event Hubs streams the telemetry.

Messages and events stay distinct. A message carries data the receiver must act on. An event is a notification the publisher has no stake in.

### 2.2 Decision Tree

Take each integration need in the solution, start at the top and stop at the
first yes. The result is the starting candidate, confirmed by the
[selection validation](#41-selection-validation) checks.

1. Is it an inventory of APIs and MCP servers? Architecture review (candidate:
   Azure API Center).
2. Is it an API call that needs a gateway with security, throttling or
   versioning? **API Management**.
3. Is it a workflow that calls other systems through connectors? **Logic Apps
   Standard**.
4. Is it a scheduled or bulk load of data? **Data Factory**; assess Fabric Data
   Factory as the options table records.
5. Is it a message the receiver must act on? **Service Bus**.
6. Is it a time-ordered event stream, or must consumers replay it? **Event
   Hubs**.
7. Is it a discrete event to react to? **Event Grid**.
8. None of these: architecture review.

Check the tier before pricing a private design. Private endpoints need Service
Bus Premium, or Event Hubs Standard or above (sources in
[3.2](#32-messages-events-and-streams)). Where
[GR-001](../standards/all-resources/GR-001-network-isolation.md) applies, budget for Service
Bus Premium, not a lower tier.

### 2.3 Alternatives and Exceptions

| What the defaults can't provide | Use instead |
| --- | --- |
| None of the above fits, such as an inventory of APIs and MCP servers | An architecture review. Candidates include Azure API Center |

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure Logic Apps Standard | PaaS | Workflows that call other systems through connectors, on single-tenant hosting | [Microsoft Learn](https://learn.microsoft.com/azure/logic-apps/single-tenant-overview-compare) |
| Azure Service Bus | PaaS | Brokered queues and topics for messages a receiver must act on | [Microsoft Learn](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-messaging-overview) |
| Azure Event Grid | PaaS | Routes discrete events from Azure services and applications to the handlers that react to them | [Microsoft Learn](https://learn.microsoft.com/azure/event-grid/overview) |
| Azure Data Factory | PaaS | Pipelines that move and orchestrate data. Transforms run in mapping data flows (Spark) or on external compute such as Databricks. Microsoft [recommends new users start with Fabric Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/introduction); record it as an alternative to assess | [Microsoft Learn](https://learn.microsoft.com/azure/data-factory/introduction) |
| Azure API Management | PaaS | API gateway, with security, throttling and versioning | [Microsoft Learn](https://learn.microsoft.com/azure/api-management/api-management-key-concepts) |
| Azure Event Hubs | PaaS | Replayable event streams ordered within each partition | [Microsoft Learn](https://learn.microsoft.com/azure/service-bus-messaging/compare-messaging-services) |

### 3.2 Messages, Events and Streams

| Service | Best fit | Ordering | Transactions and duplicates | Failed delivery | Replay |
| --- | --- | --- | --- | --- | --- |
| Service Bus | A command that a receiver must act on | FIFO within one session | Standard and Premium support transactions and optional duplicate detection | Each queue or subscription has a dead-letter queue | Completing a message removes it. There is no offset to rewind |
| Event Grid event topics | A notification that something happened | Delivery order can vary | A subscriber can receive duplicates | Configure dead-letter storage for events the service cannot deliver | No consumer offset to rewind |
| Event Hubs | A stream that several consumers read independently | Within one partition | Kafka transactions are in public preview on Premium and Dedicated | The consumer handles events it cannot process | Resume from an offset while the events are retained |

**Service Bus.** With Peek-Lock, complete the message after processing and make the business operation safe to repeat if settlement fails. With Receive-and-Delete, the broker settles the message on delivery and a receiver failure can lose it. Duplicate detection filters repeated sends with the same message ID within the configured window. It cannot detect a payment that the receiver has already processed. Clients can use AMQP or HTTP. Private endpoints require Premium. [Service tiers](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-premium-messaging) and [duplicate detection](https://learn.microsoft.com/en-us/azure/service-bus-messaging/duplicate-detection).

**Event Grid.** Namespace topics use HTTP. The namespace's MQTT broker is a separate capability. When choosing dead-lettering for a namespace topic subscription, provide a Blob Storage destination and verify Event Grid can write to it. [Event Grid namespaces](https://learn.microsoft.com/en-us/azure/event-grid/concepts-event-grid-namespaces) and [dead-letter storage](https://learn.microsoft.com/en-us/azure/event-grid/dead-letter-event-subscriptions-namespace-topics).

**Event Hubs.** A consumer that resumes from its last checkpoint can read an event again. Clients can use AMQP or Kafka, or send over HTTPS. Kafka support, private endpoints and Capture require Standard or higher. Capture writes a separate copy to storage and costs extra on Standard. Premium and Dedicated include it. Check the tier's retention limit before relying on replay. [Tier comparison](https://learn.microsoft.com/en-us/azure/event-hubs/compare-tiers), [Capture](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-capture-overview) and [Kafka transaction support](https://learn.microsoft.com/en-us/azure/event-hubs/apache-kafka-transactions).

### 3.3 APIs, Workflows and Data Movement

| Technology | Purpose | Suits | Not for |
| --- | --- | --- | --- |
| API Management | API gateway, with security, throttling and versioning | Internal and partner APIs, and the AI gateway | Moving messages or files between systems |
| Logic Apps Standard | Workflows built from connectors and actions | Orchestrating calls across SaaS, on-premises and Azure systems | High-volume data loads or streaming |
| Data Factory | Data pipelines that move data and orchestrate the steps | Scheduled or bulk loads into and out of data stores | Real-time, per-transaction integration |

## 4. Applicability

### 4.1 Selection Validation

| Check | Evidence |
| --- | --- |
| The other system or vendor supports the chosen service and protocol | Written vendor or system owner confirmation |
| Every feature the design needs is available, such as ordering, transactions, dead-lettering or replay | Feature list checked against Microsoft Learn |
| Receivers handle a repeated message or event | Design note on retries and duplicates |
| An accountable team can operate and support the service | Service ownership and support plan |

### 4.2 Use Cases

| Scenario | Outcome | Reason |
| --- | --- | --- |
| A process calls several SaaS and on-premises systems in order | Azure Logic Apps Standard | A workflow across systems |
| A business command needs ordered processing and duplicate-safe handling | Azure Service Bus | Service Bus sessions provide FIFO ordering for related messages with the same SessionId; the receiver must still process idempotently and acknowledge only after successful work. |
| A file lands in Blob Storage and starts processing | Azure Event Grid | A discrete event to react to |
| A nightly load of data into the analytics platform | Azure Data Factory | Bulk data movement |
| Compare a direct synchronous API call with a published API that accepts work for asynchronous processing. | Treat the API and asynchronous processing as separate needs. | Record whether the caller waits, the response returned, who coordinates processing and how retries or downstream failure are handled. Use the existing API and message/event defaults for their respective needs; use the architecture review route if none fits. |

## 5. References

| Reference | What it supports |
| --- | --- |
| [Choose between Azure Event Grid, Event Hubs, and Service Bus](https://learn.microsoft.com/azure/service-bus-messaging/compare-messaging-services) | Messages versus events and the messaging comparison values |
| [About API Management](https://learn.microsoft.com/azure/api-management/api-management-key-concepts) | API Management purpose |
| [Single-tenant versus multitenant Azure Logic Apps](https://learn.microsoft.com/azure/logic-apps/single-tenant-overview-compare) | Logic Apps Standard |
| [Introduction to Azure Data Factory](https://learn.microsoft.com/azure/data-factory/introduction) | Data Factory purpose |
| [What is Azure API Center?](https://learn.microsoft.com/azure/api-center/overview) | API Center as a candidate for assessment |
