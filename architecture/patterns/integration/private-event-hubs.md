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
| Maturity | Guidance. A Terraform module with mock-provider tests exists; nothing is deployed. Control coverage is in the [coverage register](../../standards/all-resources/coverage.yaml) |
| Version | 0.2 |
| Domain | Integration |
| Owner | Integration platform owner (recommended role; not appointed) |
| Last reviewed | 2026-12-08; documents, module source and Microsoft Learn sources only |

## Purpose and selection

Provide one Event Hubs namespace and its event hubs, reached over private
endpoints and authorised with Microsoft Entra ID. It does not include stream
processing, event schemas or consumer applications. The
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
helps choose between events, messages and streams; platform context is in the
[streaming platform reference architecture](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md).

| Requirement and source | Recommended decision | Alternative or trade-off |
| --- | --- | --- |
| Private access, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Standard tier or higher, private endpoints, public network access disabled. [Private endpoints are not supported in Basic](https://learn.microsoft.com/azure/event-hubs/private-link-service) | Some Azure services need the trusted-services bypass, which is a recorded exception decision. |
| Identity, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Entra ID with least-privilege data roles; [disable SAS authentication](https://learn.microsoft.com/azure/event-hubs/authenticate-shared-access-signature) | Clients that can only use SAS keys need an approved exception. If this namespace receives diagnostic data, see the untested risk under dependencies. |
| Transport, GR-002 | [Minimum TLS version](https://learn.microsoft.com/azure/event-hubs/transport-layer-security-configure-minimum-version) 1.2 | The module fixes 1.2 and cannot select 1.3. If your baseline needs 1.3, do not use the module without an approved exception or another way to set it. |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Require its four tag keys on taggable resources | Operators supply approved values. |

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

**Private event streaming with Azure Event Hubs, logical view.** Maturity: guidance; not deployed. Version 0.2,
2026-12-08; owner as above. [Source](../../diagrams/private-event-hubs-logical.mmd).

```mermaid
flowchart LR
  producers["External: producers"]
  consumers["External: consumers and checkpoint store"]
  identity["External: Microsoft Entra ID and role assignments"]
  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["In code: private endpoint"]
  end
  subgraph service["Trust boundary: Event Hubs service, outside the subnet"]
    ns["In code: namespace with system-assigned identity<br/>public network access and local auth disabled"]
    hub["In code: event hubs, partitions and consumer groups"]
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
  classDef incode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class pe,ns,hub incode
  class producers,consumers,identity,dns external
```

Legend: "In code" marks what the module is designed to configure; nothing is
verified in Azure. "External" is supplied by someone else. Subgraphs mark trust
boundaries.

Text description: producers and consumers resolve the namespace through external
private DNS, get tokens from Microsoft Entra ID, and send and receive through
the private endpoint, which the module creates in an external subnet. The
namespace and event hubs run in the Event Hubs service, not in the subnet.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Namespace | Event Hubs namespace, Standard or higher | Capacity, network and identity settings | Required | Integration platform |
| Event hub | Event hub with consumer groups | Holds the partitioned stream | Required | Integration platform; workload agrees settings |
| Private connectivity | Private endpoint and DNS zone group created by the module; private DNS zone and its links external | Private path and name resolution | Required | Network platform |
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
| Subnet, `privatelink.servicebus.windows.net` zone, zone links and routes | Network owner | Resolve to a private address from every client network; test expected denials. |
| Identities and role assignments | Identity and workload owners | Verify send and receive separately, and that unauthorised access fails. |
| Consumer checkpoint store | Workload owner | Needs its own network, identity and recovery design. |
| Azure services sending to the namespace | Platform and security owners | Private endpoints can block them. [Diagnostic settings need the trusted-services bypass](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings) when network restrictions apply. |

**Untested risk:** diagnostic settings that stream to an event hub
[use a SAS authorisation rule](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings)
with Manage, Send and Listen permissions. We found no Microsoft statement on
whether this works when SAS (local) authentication is disabled. Test it before
relying on this namespace as a diagnostic destination. Do not turn SAS back on
without an approved exception.

With geo-replication,
[Microsoft advises a private endpoint in each region and a separate
`privatelink.servicebus.windows.net` zone per region](https://learn.microsoft.com/azure/event-hubs/geo-replication),
linked only to that region's virtual network. This differs from one shared zone
in a hub.
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) does not settle
zone layout, so the network owner must decide and record it.

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Module and single-service root exist. Maturity stays guidance: no [requirement inheritance](../README.md) is recorded. Nothing is deployed, and control coverage is as the [coverage register](../../standards/all-resources/coverage.yaml) records |
| Terraform component | [`infra/terraform/modules/integration/event-hubs/`](../../../infra/terraform/modules/integration/event-hubs/README.md) |
| Version or revision | Wraps the Azure Verified Module `avm-res-eventhub-namespace` 0.2.0; the module itself is not versioned |
| Preconfigured baseline | In code: Standard or Premium, public network access off, network rules deny by default, tagged private endpoint, SAS disabled, minimum TLS 1.2, required tags, system-assigned identity with no roles granted, consumer groups, trusted-services bypass off by default |

### Deployment entrypoint

| Field | Value |
| --- | --- |
| Root configuration or deployment mechanism | [Single-service root](../../../infra/terraform/examples/event-hubs/README.md) |
| Terragrunt orchestration | None exists |
| Prerequisites | Terraform 1.9 or later (below 2.0), AzureRM 4.12 or later (below 5.0) and AzAPI 2.12 or later (below 3.0). Permissions not defined |
| State and migration | Gap: backend, locking, state key and ownership not defined |
| Deployment steps | Gap: the root README covers local validation and tests only; do not deploy from this document |
| Verification evidence | Mock-provider tests exist. No plan or deployment against Azure has been run |

[variables.tf](../../../infra/terraform/modules/integration/event-hubs/variables.tf)
is authoritative for names, types and validation.

**Choose the tier with care. Changing `sku` between Standard and Premium replaces
the namespace, which deletes its event hubs, consumer groups and retained
events.** Reject any plan that replaces the namespace. To change tier, create a
second namespace, move producers and consumers, drain or copy the events you
need, then remove the old one. See
[the module warning](../../../infra/terraform/modules/integration/event-hubs/README.md#changing-the-tier-can-delete-your-events).

| Input | Type and default | Constraint | Operator reason |
| --- | --- | --- | --- |
| `name`, `location`, `resource_group_name`, `tags` | Strings and map; required | GR-003 tag keys | Identify, place and attribute the namespace |
| `sku`, `capacity` | String and number; required | Standard (1 to 40) or Premium ([only 1, 2, 4, 6, 8, 10, 12 or 16 processing units](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-scalability)). The module rejects other values. Basic and Dedicated rejected. A change to or from Premium replaces the namespace (see below) | Demand and recovery need |
| `event_hubs` | Map; required | Partitions 1 to 32 or 1 to 100, retention 1 to 7 or 1 to 90 days (Standard or Premium); consumer groups optional | Ordering, parallelism and replay need |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | Strings; required | Existing subnet in `location` and existing zone | Private path |
| `maximum_throughput_units` | Number; default null (auto-inflate off) | Standard only; at most 20, below the Azure limit of 40 | Raise `capacity` to match any growth before the next apply |
| `trusted_service_access_enabled` | Boolean; default false | Enable only with approval | Dependency on a trusted service |
| `lock` | Object; default null (off) | `CanNotDelete` only; set for production (recommendation) | Delete protection |
| `enable_telemetry` | Boolean; default false | None | Module usage telemetry |

The module does not check these
[service quotas](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas),
so check them before planning: Premium limits partitions to 200 per processing
unit across the namespace; Standard allows 10 event hubs per namespace and 20
consumer groups per event hub.

Outputs are `id`, `name` and `event_hub_ids`. The module has no input for TLS
version, diagnostic settings, customer-managed keys, role assignments, Capture
or regional recovery. Diagnostic settings and customer-managed keys are accepted
by the Microsoft module but not applied. Create diagnostic settings separately.
A change to the baseline above needs architecture review.

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Single region, Standard or Premium | Baseline | [Zone redundancy is automatic in supported regions](https://learn.microsoft.com/azure/reliability/reliability-event-hubs), in all service tiers; no region failover. Confirm that your namespace has it | In the module; not deployed or tested |
| Geo-replication, Premium or Dedicated | Low tolerance for event loss | Replicates metadata and events; promotion is manual; private networking needed in each region. Forced promotion with asynchronous replication can lose events | Not designed |
| Metadata geo-disaster recovery, Standard or higher | Events can be lost or recovered later | [Replicates metadata only](https://learn.microsoft.com/azure/event-hubs/event-hubs-geo-dr), not events, Entra role assignments or registered schemas. Failover is manual and one way. Both namespaces need private endpoints before pairing, and creating one on the primary fails while paired | Not designed |
| Dedicated | Isolation or scale need | Zone support needs at least three capacity units | Not designed |

Microsoft pages conflict on returning to the original region after metadata
geo-disaster recovery. The [runbook](../../runbooks/event-hubs.md) uses a new,
empty namespace.

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | Ordering is [guaranteed only within a partition](https://learn.microsoft.com/azure/reliability/reliability-event-hubs). Recovery targets are a gap. |
| Security | Private path does not replace identity or authorisation. |
| Cost Optimization | Capacity, Capture, replication and private endpoints add cost; estimate before use. |
| Operational Excellence | Monitoring, alerts and ownership are gaps; see [central monitoring](../management/central-monitoring.md). |
| Performance Efficiency | Demand, partition count and capacity are gaps. |
| Identity | The module always creates a system-assigned identity on the namespace and grants it no roles. It creates no role assignments for producers or consumers. |
| Network | The module creates the private endpoint and its DNS zone group, not the subnet, DNS zone, zone links or routes. |
| Data | Classification, residency and retention are workload inputs. Customer-managed keys are not designed, and the module cannot apply them. [They need Premium or Dedicated and a new or empty namespace](https://learn.microsoft.com/azure/event-hubs/configure-customer-managed-key), so decide before creation: adding them later can mean a new namespace and moving clients. |
| Operations | Consumers can reprocess after a restart; processing must be idempotent. |

## Requirement inheritance

This pattern does not yet record how it meets each line of a resource
standard. This is a gap. The table in Purpose and selection lists recommended
needs, not registered requirements.

## Guardrail lifecycle mapping

The [guardrail coverage register](../../standards/all-resources/coverage.yaml), entry
`integration/event-hubs`, records which Checkov, OPA and Azure Policy controls
exist and their gaps. The module's input validation and mock tests are not
guardrail controls.

| Guardrail | Intent for this pattern | Owner |
| --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Public access off, private paths and DNS | Network and policy |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | TLS baseline and identity-only access | Security and policy |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Four required tags | Governance and policy |

Microsoft also publishes
[built-in Azure Policy definitions for Event Hubs](https://learn.microsoft.com/azure/event-hubs/policy-reference),
including public access, private link, local authentication and TLS, which
relate to GR-001 and GR-002. They have not been mapped, assigned or tested
here, and some are previews.

Live assignment, runtime compliance, drift monitoring and exception handling are
not set up; follow each guardrail's exception rules.

## Tests and validation

None of these has been run against Azure. The module's mock-provider tests do
not replace them.

| Requirement or control | Recommended test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Private access | Send and receive from approved networks; public and unapproved paths fail | Not run | Network owner |
| Identity | Entra access succeeds by role; SAS and wrong-role access fail | Not run | Security owner |
| TLS | Client below the minimum version is rejected | Not run | Security owner |
| Recovery | Consumer restart reprocesses without duplicate side effects | Not run | Workload owner |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | See the [coverage register](../../standards/all-resources/coverage.yaml) | Policy engineer |

## Operations

The platform owner must configure monitoring for throttling, capacity,
errors and consumer lag, review role assignments, and agree who triggers any
regional promotion. Consumers own checkpoints, retries and idempotency.
The [operations and recovery runbook](../../runbooks/event-hubs.md) covers lag,
throttling, failover and a deleted namespace. It is untested, and thresholds,
recovery targets and approvals are your inputs.

## Known limitations

- No Azure tests or recorded requirement inheritance. The module has not been planned or
  deployed against Azure.
- The module cannot select TLS 1.3, create diagnostic settings or apply
  customer-managed keys, and caps auto-inflate at 20 throughput units.
- Capture, Schema Registry, customer-managed keys and multi-region are not
  designed. Customer-managed keys can be set only on a new or empty Premium or
  Dedicated namespace.
- Diagnostic streaming into a namespace with SAS disabled is untested.
- Azure service integrations that need the trusted-services bypass are not
  assessed.

## Related artefacts and sources

- [Streaming platform reference architecture](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md)
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
- Microsoft Learn, opened 2026-12-08 and not verified in a deployment:
  [Private endpoints for Event Hubs](https://learn.microsoft.com/azure/event-hubs/private-link-service),
  [Authorise with Microsoft Entra ID](https://learn.microsoft.com/azure/event-hubs/authorize-access-azure-active-directory),
  [Shared access signatures and disabling local authentication](https://learn.microsoft.com/azure/event-hubs/authenticate-shared-access-signature),
  [Minimum TLS version](https://learn.microsoft.com/azure/event-hubs/transport-layer-security-configure-minimum-version),
  [Reliability in Event Hubs](https://learn.microsoft.com/azure/reliability/reliability-event-hubs),
  [Diagnostic settings](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings),
  [Geo-replication](https://learn.microsoft.com/azure/event-hubs/geo-replication),
  [Geo-disaster recovery](https://learn.microsoft.com/azure/event-hubs/event-hubs-geo-dr),
  [Customer-managed keys](https://learn.microsoft.com/azure/event-hubs/configure-customer-managed-key),
  [Built-in policy definitions](https://learn.microsoft.com/azure/event-hubs/policy-reference),
  [Scalability](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-scalability),
  [Quotas and limits](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas).
- [Operations and recovery runbook](../../runbooks/event-hubs.md) and
  [Microsoft recommendations and our answer](../../standards/event-hubs.md#also-advised-by-microsoft)
