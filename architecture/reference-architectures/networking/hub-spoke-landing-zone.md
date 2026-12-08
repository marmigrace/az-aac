---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure landing zone with hub-and-spoke networking

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not implemented or tested end-to-end. Related networking work is partial and not yet verified end to end |
| Version | 0.1 |
| Domain | Networking; governance, security and management |
| Last reviewed | 2026-12-08 |

## Summary

This reference recommends a generic landing zone for workloads that need shared
connectivity and separate network trust boundaries. A centrally operated hub
connects to workload spokes; private service access, DNS, governance and
operations are designed together. [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md)
is recommended, not accepted. This document is a design starting point, not a
deployable or production-ready solution.

## Scope and assumptions

### Intended use

- One Azure region as an initial logical footprint, with a hub and one or more
  workload spokes, potentially across subscriptions.
- A platform team provides shared networking and governance; workload teams
  own applications, data and their approved flows.

### Out of scope

Application design, detailed hybrid connectivity, multi-region failover,
specific ingress products, tenant bootstrap and a complete security operating
model. Hybrid connectivity and public ingress are optional, not assumed.

### Prerequisites and operator decisions

- The organisation provides an Azure tenant, authorised subscription and
  management-group structure, ownership, permissions and an approved region.
  Confirm service availability, quotas and applicable regulatory boundaries.
- Network owners allocate non-overlapping address space and subnet capacity,
  including growth and any hybrid networks. Agree spoke boundaries, peering,
  routes, inspection, egress and failure modes before implementation.
- Identity and governance owners define least-privilege access, privileged
  operations, policy assignment scope, exceptions and the approved tag-value
  catalogue. Agree ownership of shared-resource charges.
- Workload owners provide data classification, dependency and traffic
  inventory, availability and recovery objectives, expected throughput, budget,
  support hours and required ingress. All targets are **TBD** per workload.
- Operators provide an approved, access-controlled Terraform state backend,
  deployment identity and change process. State and plans can contain sensitive
  information and must not be committed.

## Workload requirements

| Requirement | Design response and evidence required |
| --- | --- |
| Isolation | [GR-001](../../guardrails/GR-001-network-isolation.md): approved ingress, egress and inter-segment flow matrix; test permitted and denied paths. |
| Data protection | [GR-002](../../guardrails/GR-002-encryption-and-tls.md): service-appropriate encryption, approved encrypted transport and TLS baseline; record settings and tests. |
| Cost allocation | [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): approved `cost_centre`, `owner`, `environment` and `data_classification` values on taggable resources; reconcile attribution. |
| Availability and recovery | Workload owner sets targets; platform and workload owners agree dependency recovery and test evidence. |
| Performance and cost | Workload owner supplies traffic, latency and budget targets; platform owner measures shared-service capacity and cost. |
| Operations | Named platform, workload, identity, security and governance owners agree monitoring, escalation and change procedures. |

## Architecture

### Logical diagram and trust boundaries

```text
 Optional users / hybrid clients (external trust boundary)
             |
   approved ingress or hybrid connectivity, if needed
             |
 +-----------v--------------------------------------------------+
 | Azure landing zone: governance and identity boundaries       |
 |                                                              |
 |  Hub network (shared platform trust boundary)                 |
 |  connectivity, DNS integration, optional inspection / egress |
 |        | peering and explicitly controlled routes            |
 |        +-------------------------+                            |
 |        v                         v                            |
 |  Spoke A: workload boundary   Spoke B: separate boundary      |
 |  workload + private endpoint  workload + private endpoint    |
 |        |                         |                            |
 +--------|-------------------------|----------------------------+
          v                         v
   supported Azure services (service and data boundaries)
   Private Link path; service authentication still required
```

This is a logical view, not an instruction to place all endpoints in workload
spokes. Endpoint placement, DNS and access from other networks require
service-specific design. Hub-spoke and peering do not by themselves enforce
isolation or make spoke-to-spoke peering transitive; explicitly design and
verify intended paths and controls. See [hub-spoke topology](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke)
and [virtual network peering](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview).

### Components and roles

| Component | Role and responsibility |
| --- | --- |
| Management groups, subscriptions and resource groups | Governance owners define scope and delegation; platform and workload owners manage their respective resources. |
| Hub and spoke virtual networks, peering, routes and network rules | Network platform owner provides shared connectivity; workload owners specify required paths. Inspection or controlled egress is selected where required, not assumed to be configured. |
| Private endpoints and private DNS integration | Network and service owners provide supported private service paths and DNS resolution for intended clients; see [Private Link](https://learn.microsoft.com/azure/private-link/private-link-overview) and [private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns). |
| Identity and access | Identity owner provides scoped access; workload owner uses managed identities where supported and authorises access at the target service. |
| Monitoring and governance | Platform and governance owners define telemetry, alerts, policy scope and cost reporting; these are dependencies, not existing controls in this design. |

### Applicable recommended golden patterns

These are **recommended names**, not deployable components. Only a single-VNet
[component pattern](../../patterns/networking/virtual-network.md) exists; it is
buildable but not verified end to end. Each needs a pattern contract, parameters, tests, operational
ownership and applicable guardrail lifecycle evidence. The
[pattern index](../../patterns/README.md) records current readiness.

| Requirement | Recommended golden pattern and role | Dependencies and implementation gap |
| --- | --- | --- |
| GR-001: segmentation and connectivity | **Hub-and-spoke virtual network**: hub, spokes and approved connectivity | Network owner supplies address plan, peering, routing, rules and capacity. The [`networking/virtual-network` module](../../../infra/terraform/modules/networking/virtual-network/README.md) exists and creates one VNet and the subnets you list. It can associate existing security groups, route tables, NAT gateways and a DDoS plan, but creates none of them and no peering; it is not verified end to end. Inspection and egress also need a selected implementation. |
| GR-001: private service access | **Private endpoint and DNS integration**: private access and client resolution | Service and network owners validate service support, endpoint placement, DNS links/resolution and public-access setting. The register's `networking/private-link-dns/` module is planned, not present. |
| GR-001/002/003: governance | **Landing zone policy guardrails**: scoped controls and exceptions | Governance and policy owners define assignments and enforcement; `governance/policy-guardrails/` is planned, not present. Existing ACR-specific controls are not evidence of landing-zone-wide coverage. |
| GR-002/003: operations | **Landing zone monitoring and cost attribution**: telemetry and allocation | Management and governance owners select destinations, retention, alerting and allocation. `management/monitor/` and `governance/cost-management-export/` are planned, not present. |

These names do not establish fixed module boundaries or parameter contracts.
Terraform and policy owners must agree them with the repository owner before
implementation. For every applicable guardrail, trace Checkov, OPA policy and
unit tests, and Azure Policy definitions to the actual resource and behaviour;
coverage and assignment here are unverified.

### Workload flows

1. **User or hybrid ingress:** an external client crosses an approved ingress
   or hybrid connectivity boundary, if required, to an authorised workload.
   The workload owner specifies protocol, authentication and allowed source;
   unsolicited inbound access is denied by default.
2. **Spoke to service:** a workload resolves the service name through its
   approved DNS path and connects to a private endpoint for a supported
   service. The service separately authenticates and authorises the workload.
   Disable public network access by default where configurable; endpoint
   creation alone is not evidence that public access is disabled.
3. **Spoke to spoke or external egress:** only documented flows are allowed.
   When central inspection is required, network owners design forward and
   return routes through the chosen inspection path and validate both
   directions; direct egress requires an approved exception.
4. **Control and operations:** authorised operators and deployment identities
   make scoped management changes; telemetry reaches approved destinations.
   Management-plane access, telemetry transport and any required service
   dependencies need their own flow and identity review.

## Workload-specific design decisions

- **Boundaries:** group spokes by workload, environment and trust; decide
  whether shared services are separate from workload boundaries. Hub
  centralisation reduces duplication but introduces shared dependencies.
- **Identity and data:** prefer supported managed identities and least
  privilege; use the approved secure fallback described in GR-002 otherwise.
  Verify service encryption at rest and encrypted internal and external
  transport, with TLS 1.2 or higher where supported and required by the
  approved baseline. Customer-managed keys are conditional on requirements
  and service support; assign key recovery and rotation before adoption.
- **Exceptions:** for unsupported private endpoints, required public access,
  direct egress or an unmet encryption baseline, document the reason,
  compensating controls, accountable approver and review or expiry date.
- **Recovery and operations:** shared DNS, routes, inspection and connectivity
  can affect multiple spokes. Owners must agree availability design,
  capacity, monitoring, recovery order, escalation and tested restoration
  against workload targets; no redundancy or failover is implied here.
- **Cost and performance:** shared services can reduce duplication but add
  inspection latency, capacity constraints and shared costs. Measure traffic
  and allocate costs; select SKUs and scaling only after requirements and
  regional support are known.

## Well-Architected Framework alignment

This is a recommended workload-level assessment, not evidence of compliance. See
the [five pillars](https://learn.microsoft.com/azure/well-architected/pillars).

| Pillar | Design response | Trade-off or outstanding work |
| --- | --- | --- |
| Reliability | Identify shared hub, DNS and connectivity failure domains. | Set recovery targets, design redundancy and test failure and restoration. |
| Security | Apply GR-001 and GR-002, least privilege and service authorisation across boundaries. | Verify service support, actual paths, policy coverage and exceptions. |
| Cost Optimization | Apply GR-003 and attribute shared costs. | Select budgets and allocation rules; tags alone do not ensure attribution. |
| Operational Excellence | Assign platform and workload ownership, telemetry and change procedures. | Build runbooks, alerts, escalation and evidence collection; none are supplied. |
| Performance Efficiency | Size shared paths using workload traffic and latency requirements. | Benchmark inspection, DNS and service paths; review capacity and limits. |

## Alternatives and variants

| Alternative | When it may fit | Trade-off |
| --- | --- | --- |
| Separate workload networks without a shared hub | Few isolated workloads with little shared connectivity | Less central dependency, but shared services and operations may be duplicated. |
| Hub-spoke with inspection or hybrid connectivity | Required by flow, security or connectivity needs | Added cost, routing complexity and central failure modes; validate product and capacity choices. |
| Public service access by exception | Private connectivity unsupported or a justified requirement exists | Exposure and compensating controls need explicit approval and periodic review. |

## Deployment composition

The only cross-domain composition location is
[`infra/terraform/environments/reference-landing-zone/`](../../../infra/terraform/environments/reference-landing-zone/README.md).
It is scaffolding with no deployable configuration. Future composition should
connect independently owned, flat modules without sibling module
calls. Each module uses the provider it requires; the VNet module wraps an Azure
Verified Module on AzAPI. Operators must supply approved region, subscription scope at runtime,
address plan, routing and DNS decisions, identity and access, tags, state and
service-specific inputs; no tenant identifiers, addresses or credentials
belong in this document or source control.

A single-VNet module and
[example root](../../../infra/terraform/examples/virtual-network/README.md)
exist but are not verified end to end. The private endpoint and DNS,
governance and monitoring modules described above do not exist. Terraform and policy engineering owners must implement and test the
components and applicable controls, with cross-area work coordinated through
the repository owner. No deployment, integration or production readiness is
claimed.

## Workload validation checklist

- [ ] Confirm requirements, owners, region, quotas, address allocation and
  approved flow matrix; record decisions and exceptions.
- [ ] Verify DNS and private endpoint support, public-access settings,
  service authentication, permitted and denied paths, and return routing
  from representative clients.
- [ ] Verify encryption, TLS, identity, effective tags and cost attribution;
  document exceptions and ownership.
- [ ] Test shared-service failure, recovery, monitoring, capacity and
  operational handover against agreed targets.
- [ ] Verify pattern contracts, implementation, tests and each applicable
  Checkov, OPA/test and Azure Policy mapping and assignment; record gaps.
- [ ] Review all five pillars, linked guidance and current Microsoft Learn
  documentation; record service-specific evidence before deployment.

## Limitations and operational responsibilities

The network platform owner operates connectivity, routes, DNS and shared
capacity; workload owners maintain flows, service access and recovery
requirements. Identity and security owners review access and data protection;
governance owners maintain policy, exceptions and tag allocation. Management
owners maintain monitoring and escalation. Agree hand-offs and support
coverage before use. Service capabilities and control coverage vary; no
automated enforcement or Azure behaviour has been tested for this design.

## Related artefacts and Microsoft Learn sources

- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md);
  [GR-001](../../guardrails/GR-001-network-isolation.md),
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md),
  [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- [Networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
  and [domain register](../../capabilities/azure-domain-register.yaml).
- Microsoft Learn: [Hub-spoke topology](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke),
  [virtual network peering](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview),
  [Private Link](https://learn.microsoft.com/azure/private-link/private-link-overview),
  [private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
- Microsoft Learn: [Managed identities](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview),
  [Azure encryption](https://learn.microsoft.com/azure/security/fundamentals/encryption-overview),
  [TLS](https://learn.microsoft.com/en-us/azure/security/fundamentals/encryption-overview#tls-encryption),
  [resource tags](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources),
  [cost allocation](https://learn.microsoft.com/azure/cost-management-billing/costs/allocate-costs).
- VNet component: [pattern](../../patterns/networking/virtual-network.md),
  [runbook](../../runbooks/virtual-network.md),
  [sample workload design](../../workload-designs/virtual-network-sample.md),
  [requirement register](../../requirements/vnet.yaml).
