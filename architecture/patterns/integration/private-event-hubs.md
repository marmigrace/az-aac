---
type: pattern
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private event streaming with Azure Event Hubs

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance only, no Terraform yet; no policy-as-code or tests exist |
| Version | 0.1 |
| Domain | [Integration](../../capabilities/azure-domain-register.yaml) |
| Owner | Integration platform owner (recommended role; not appointed) |
| Last reviewed | 2026-12-08; documentation only |

## Purpose and selection

Provide one Event Hubs namespace and its event hubs, reached over private
endpoints and authorised with Microsoft Entra ID. It does not include stream
processing, event schemas or consumer applications. The
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
helps choose between events, messages and streams; platform context is in the
[streaming platform reference architecture](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md).

| Requirement and source | Recommended decision | Alternative or trade-off |
| --- | --- | --- |
| Private access, [GR-001](../../guardrails/GR-001-network-isolation.md) | Standard tier or higher, private endpoints, public network access disabled. [Private endpoints are not supported in Basic](https://learn.microsoft.com/azure/event-hubs/private-link-service) | Some Azure services need the trusted-services bypass, which is a recorded exception decision. |
| Identity, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Entra ID with least-privilege data roles; [disable SAS authentication](https://learn.microsoft.com/azure/event-hubs/authenticate-shared-access-signature) | Clients that can only use SAS keys need an approved exception. |
| Transport, GR-002 | Set the [minimum TLS version](https://learn.microsoft.com/azure/event-hubs/transport-layer-security-configure-minimum-version) to the approved baseline | Test every client before raising it. |
| Cost metadata, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Require its four tag keys on taggable resources | Operators supply approved values. |

### When to use

Use it for a time-ordered event stream that several consumers read
independently, where clients have a private network path to Azure.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| Commands or work items needing per-message settlement | A stream is read by position, not completed per message | Assess [Service Bus](../../reference-architectures/integration/azure-service-bus-messaging-platform.md) |
| Reacting to discrete state changes | Routing and per-subscriber delivery are needed | [Event distribution pattern](event-grid-event-distribution.md) |
| Long-term storage of events | [Event Hubs is not designed for it](https://learn.microsoft.com/azure/reliability/reliability-event-hubs) | A data store; assess Capture |
| Enabling public access to fix a connection failure | Breaks GR-001 | Fix DNS, routing or the endpoint |

### Use cases

Illustrative, none tested:

- Application and device telemetry streamed to several processors.
- Kafka clients that connect to a managed endpoint, subject to compatibility
  testing.

## Logical diagram

**Private event streaming with Azure Event Hubs, logical view.** Maturity: guidance; not deployed. Version 0.1,
2026-12-08; owner as above. [Source](../../diagrams/private-event-hubs-logical.mmd).

```mermaid
flowchart LR
  producers["External: producers"]
  consumers["External: consumers and checkpoint store"]
  identity["External: Microsoft Entra ID and role assignments"]
  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["External: private endpoint"]
  end
  subgraph service["Trust boundary: Event Hubs service, outside the subnet"]
    ns["Not in code: namespace<br/>public network access and local auth disabled"]
    hub["Not in code: event hub, partitions and consumer groups"]
  end
  dns["External: private DNS zone"]
  producers -->|"send"| pe
  consumers -->|"receive"| pe
  pe -->|"Private Link"| ns
  ns -->|"contains"| hub
  producers -->|"get token"| identity
  consumers -->|"get token"| identity
  producers -.->|"resolve name"| dns
  consumers -.->|"resolve name"| dns
  classDef notincode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class ns,hub notincode
  class producers,consumers,identity,pe,dns external
```

Legend: "Not in code" is within the recommended component and is not in source.
"External" is supplied by someone else. Subgraphs mark trust boundaries.

Text description: producers and consumers resolve the namespace through external
private DNS, get tokens from Microsoft Entra ID, and send and receive through
an external private endpoint. The namespace and event hubs run in the Event
Hubs service, not in the subnet.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Namespace | Event Hubs namespace, Standard or higher | Capacity, network and identity settings | Required | Integration platform |
| Event hub | Event hub with consumer groups | Holds the partitioned stream | Required | Integration platform; workload agrees settings |
| Private connectivity | Private endpoint and private DNS zone | Private path and name resolution | Required | Network platform |
| Capture | Event Hubs Capture to storage | Keeps a copy of events | Optional | Data owner |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| Producer | Event hub | Send events | AMQP, Kafka or HTTPS over TLS; Entra identity with Azure Event Hubs Data Sender |
| Consumer | Event hub | Receive and checkpoint | AMQP or Kafka over TLS; Entra identity with Azure Event Hubs Data Receiver |

## Assumptions, dependencies and constraints

[Role assignments](https://learn.microsoft.com/azure/event-hubs/authorize-access-azure-active-directory) can be
scoped to the namespace, event hub or consumer group; use the narrowest that
works. The [private endpoint](https://learn.microsoft.com/azure/event-hubs/private-link-service) must be in the same
region as its virtual network; the namespace can be elsewhere. With public
access disabled, DNS lookups and TCP connections to the public endpoint can
still succeed because traffic is blocked at the application layer.

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Private endpoint, `privatelink.servicebus.windows.net` zone and routes | Network owner | Resolve to a private address from every client network; test expected denials. |
| Identities and role assignments | Identity and workload owners | Verify send and receive separately, and that unauthorised access fails. |
| Consumer checkpoint store | Workload owner | Needs its own network, identity and recovery design. |
| Azure services sending to the namespace | Platform and security owners | Private endpoints can block them. [Diagnostic settings need the trusted-services bypass](https://learn.microsoft.com/azure/azure-monitor/platform/diagnostic-settings) when network restrictions apply. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Guidance only, no Terraform yet |
| Terraform component | `infra/terraform/modules/integration/event-hubs/` (path in the domain register; does not exist) |
| Version or revision | Gap: no code |
| Preconfigured baseline | Recommended, not in code: Standard or higher, public network access disabled, SAS disabled, minimum TLS at the approved baseline, GR-003 tags |

### Deployment entrypoint

Gap for every field: root configuration or deployment mechanism,
Terragrunt orchestration, prerequisites, state and migration, deployment steps
and verification evidence. Nothing has been run. Parameter types, defaults and
validation below are not designed.

| Parameter | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| Name, location, resource group, tags | Required | Not designed | Placement and cost allocation |
| SKU and capacity | Required | Standard, Premium or Dedicated; Dedicated needs separate design | Demand and recovery need |
| Event hubs, partition counts, retention, consumer groups | Required | Check tier limits | Workload ordering, parallelism and replay need |
| Minimum TLS version | No default chosen | 1.2 or 1.3 | GR-002 baseline |
| Trusted-services bypass | Recommended off | Enable only with approval | Dependency on a trusted service |

No outputs exist in code. A change to the baseline above needs architecture review.

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Single region, Standard or Premium | Baseline | [Zone redundancy is automatic in supported regions](https://learn.microsoft.com/azure/reliability/reliability-event-hubs); no region failover | Guidance only, no Terraform yet |
| Geo-replication, Premium or Dedicated | Low tolerance for event loss | Replicates metadata and events; promotion is manual; private networking needed in each region | Not designed |
| Metadata geo-disaster recovery, Standard or higher | Events can be lost or recovered later | Replicates metadata only; failover is manual; role assignments do not replicate | Not designed |
| Dedicated | Isolation or scale need | Zone support needs at least three capacity units | Not designed |

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | Ordering is [guaranteed only within a partition](https://learn.microsoft.com/azure/reliability/reliability-event-hubs). Recovery targets are a gap. |
| Security | Private path does not replace identity or authorisation. |
| Cost Optimization | Capacity, Capture, replication and private endpoints add cost; estimate before use. |
| Operational Excellence | Monitoring, alerts and ownership are gaps; see [central monitoring](../management/central-monitoring.md). |
| Performance Efficiency | Demand, partition count and capacity are gaps. |
| Identity | The recommended component would create no identities or role assignments. |
| Network | The recommended component would create no endpoint, DNS zone or routes. |
| Data | Classification, residency and retention are workload inputs. Customer-managed keys are not designed. |
| Operations | Consumers can reprocess after a restart; processing must be idempotent. |

## Requirement inheritance

No requirement register exists for this service, so this pattern has no
`private-event-hubs.requirements.yaml`. This is a gap. The table in Purpose and selection
lists recommended needs, not registered requirements.

## Guardrail lifecycle mapping

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../guardrails/GR-001-network-isolation.md): public access off, private paths and DNS | Missing | Policy and tests missing | No definition or assignment | Gap; network and policy owners |
| [GR-002](../../guardrails/GR-002-encryption-and-tls.md): TLS baseline and identity-only access | Missing | Policy and tests missing | No definition or assignment | Gap; security and policy owners |
| [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): four required tags | Missing | Policy and tests missing | No definition or assignment | Gap; governance and policy owners |

No check runs at any stage. Runtime compliance, drift monitoring and exception
handling are not set up; follow each guardrail's exception rules.

## Tests and validation

| Requirement or control | Recommended test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Private access | Send and receive from approved networks; public and unapproved paths fail | Not run | Network owner |
| Identity | Entra access succeeds by role; SAS and wrong-role access fail | Not run | Security owner |
| TLS | Client below the minimum version is rejected | Not run | Security owner |
| Recovery | Consumer restart reprocesses without duplicate side effects | Not run | Workload owner |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | Gap; no controls | Policy engineer |

## Operations

The platform owner must configure monitoring for throttling, capacity,
errors and consumer lag, review role assignments, and agree who triggers any
regional promotion. Consumers own checkpoints, retries and idempotency.
No runbook exists (gap).

## Known limitations

- No component, entrypoint, controls or tests.
- Capture, Schema Registry, customer-managed keys and multi-region are not
  designed.
- Azure service integrations that need the trusted-services bypass are not
  assessed.

## Related artefacts and sources

- [Streaming platform reference architecture](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md)
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md)
- Microsoft Learn, opened 2026-12-08 and not verified in a deployment:
  [Private endpoints for Event Hubs](https://learn.microsoft.com/azure/event-hubs/private-link-service),
  [Authorise with Microsoft Entra ID](https://learn.microsoft.com/azure/event-hubs/authorize-access-azure-active-directory),
  [Shared access signatures and disabling local authentication](https://learn.microsoft.com/azure/event-hubs/authenticate-shared-access-signature),
  [Minimum TLS version](https://learn.microsoft.com/azure/event-hubs/transport-layer-security-configure-minimum-version),
  [Reliability in Event Hubs](https://learn.microsoft.com/azure/reliability/reliability-event-hubs),
  [Diagnostic settings](https://learn.microsoft.com/azure/azure-monitor/platform/diagnostic-settings).
