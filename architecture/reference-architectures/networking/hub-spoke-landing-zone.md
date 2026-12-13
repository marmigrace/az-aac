---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure landing zone with hub-and-spoke networking

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not implemented or tested end-to-end. Related networking work is partial and not yet verified end to end |
| Version | 0.1 |
| Domain | Networking; governance, security and management |
| Last reviewed | 2026-12-12. Checked the Terraform composition, peering and outbound access. |

## Summary

This is a design starting point for workloads that need shared connectivity and
separate network trust boundaries. It is not a deployable or production-ready
solution.

A **hub** is a centrally operated virtual network (VNet) with shared services. A
**spoke** is a workload VNet connected to the hub by **peering**, a direct link
between two VNets. Private service access, Domain Name System (DNS), governance
and operations are designed together.

This is an older workload-oriented design, not a platform reference
architecture. Choose the document that fits your task:

| Your task | Use |
| --- | --- |
| Compose a workload's connectivity, flows and checks | This document |
| Design or run the shared hub, its interfaces and platform validation | [Hub-and-spoke platform](hub-spoke-platform.md) |
| Design private endpoints and private DNS as a shared service | [Private service connectivity platform](private-service-connectivity-platform.md) |

Neither this document nor the platform design supersedes
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md),
the architecture decision record for this topology. ADR-0001 is recommended,
not accepted.

To start, follow [Next steps](#next-steps).

## Scope and assumptions

### Intended use

- One Azure region as an initial logical footprint, with a hub and one or more
  workload spokes, potentially across subscriptions.
- A platform team provides shared networking and governance. Workload teams
  own applications, data and their approved flows.

### Out of scope

Application design, detailed hybrid (on-premises) connectivity, multi-region
failover, specific ingress products, tenant bootstrap and a complete security
operating model. Hybrid connectivity and public ingress are optional, not
assumed.

### Prerequisites and operator decisions

- **The organisation** provides an Azure tenant, authorised subscription and
  management-group structure, ownership, permissions and an approved region.
  Confirm service availability, quotas and applicable regulatory boundaries.
- **Network owners** allocate non-overlapping address space and subnet
  capacity, including growth and any hybrid networks. Before implementation,
  they agree:
  - spoke boundaries, peering, routes, inspection, egress and failure modes
  - an explicit outbound method for each subnet that needs one (see
    [Workload flows](#workload-flows))
  - who owns each private DNS zone, whether zones are central or per spoke, and
    which VNets link to them
- **Identity and governance owners** define least-privilege access, privileged
  operations, policy assignment scope, exceptions and the approved tag-value
  catalogue. They agree who owns shared-resource charges.
- **Workload owners** provide data classification, dependency and traffic
  inventory, availability and recovery objectives, expected throughput, budget,
  support hours and required ingress. All targets are **TBD** per workload.
- **Operators** provide an approved, access-controlled Terraform state backend,
  deployment identity and change process. State and plans can contain sensitive
  information and must not be committed.

### Next steps

Do these in order. Record each result with its owner. A step is complete when
the named owner has recorded and approved it.

1. Organisation: confirm tenant, subscriptions, region, quotas and owners.
2. Workload owner: supply the inventory, targets and required ingress.
3. Network owner: decide spoke boundaries and the address plan.
4. Network and security owners: approve the flow matrix, a list of permitted
   ingress, egress and inter-segment paths. Include inspection and the outbound
   method.
5. Network and service owners: decide private endpoint placement and DNS.
6. Identity and governance owners: decide access, policy scope, tags and cost
   ownership.
7. Operators: set up the state backend and deployment identity.
8. Engineering and network owners: build and test, using the table below.
9. All owners: complete the
   [Workload validation checklist](#workload-validation-checklist).

| What | Today |
| --- | --- |
| One VNet and its subnets | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [example root](../../../infra/terraform/examples/virtual-network/README.md) exist, not verified end to end. Do not deploy with the root's local-state default. The root gives its subnets no outbound internet path. |
| Hub and spoke peering | The [reference landing zone](#deployment-composition) creates both peering directions. |
| Routes, security rules, outbound resources and inspection | Configure and test these separately. |
| Private endpoints and private DNS | Separate DNS-zone and registry-endpoint candidates exist. The optional composition supplies selected private paths, with live access unverified. |
| Policy assignment, monitoring, cost allocation | The landing zone does not configure these. Plan them separately. |

## Workload requirements

A **guardrail** (GR) is a repository requirement that applies across resources.
The [virtual network standard](../../standards/virtual-network.md) lists what
each VNet must have.

| Requirement | Design response and evidence required |
| --- | --- |
| Isolation | [GR-001](../../standards/all-resources/GR-001-network-isolation.md): approved ingress, egress and inter-segment flow matrix; test permitted and denied paths. |
| Data protection | [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): service-appropriate encryption, approved encrypted transport and Transport Layer Security (TLS) baseline; record settings and tests. |
| Cost allocation | [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): approved `cost_centre`, `owner`, `environment` and `data_classification` values on taggable resources; reconcile attribution. |
| Availability and recovery | Workload owner sets targets; platform and workload owners agree dependency recovery and test evidence. |
| Performance and cost | Workload owner supplies traffic, latency and budget targets; platform owner measures shared-service capacity and cost. |
| Operations | Named platform, workload, identity, security and governance owners agree monitoring, escalation and change procedures. |

## Architecture

### Logical diagram and trust boundaries

The upper view shows the network relationships. The lower view follows a workload request in one spoke.

![Each spoke peers independently with the regional hub. A workload can use a local private endpoint without sending service traffic through the hub.](../../diagrams/landing-zone-boundaries.drawio.svg)

The two peering pairs connect each spoke to the hub. The application still needs permission to use the service.

[Edit the logical view in draw.io](../../diagrams/landing-zone-boundaries.drawio). Design example, 12 December 2026.

A **private endpoint** is a private IP address in your VNet for a service
reached through Azure Private Link.

This is a logical view, not an instruction to place all endpoints in workload
spokes. Endpoint placement, DNS and access from other networks require
service-specific design.

Hub-spoke and peering do not by themselves enforce isolation. Peering does not
make spoke-to-spoke traffic transitive. Full connectivity between two peered
VNets is the default. Explicitly design and verify intended paths and controls.
See [hub-spoke topology](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke)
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

A **golden pattern** is a reusable design for one service, mapped to a Terraform
component and its guardrails. The name does not mean it is built or tested.
The names in the table are **recommended names**, not deployable components.
Related patterns include:

- [Hub and spoke](../../patterns/networking/hub-spoke-platform.md): one
  subscription and region. [Check the peering policy limits](hub-spoke-platform.md#build-order)
  before choosing inspection or gateway transit.
- [Virtual Network](../../patterns/networking/virtual-network.md): buildable,
  not verified end to end.
- [Private Link and private DNS](../../patterns/networking/privatelink-standard.md):
  guidance. Endpoint and DNS candidates exist. The VNet test did not verify the private path or integrated controls.

Each recommended pattern needs a pattern contract, parameters, tests,
operational ownership and **guardrail lifecycle** evidence for each applicable
guardrail. That evidence is a Checkov check, an Open Policy Agent (OPA) policy
with unit tests and an Azure Policy definition. The [pattern index](../../patterns/README.md) records current
readiness.

| Requirement | Recommended golden pattern and role | Dependencies and implementation gap |
| --- | --- | --- |
| GR-001: segmentation and connectivity | **Hub-and-spoke virtual network**: hub, spokes and approved connectivity | Network owner supplies address plan, peering, routing, rules and capacity. The [`networking/virtual-network` module](../../../infra/terraform/modules/networking/virtual-network/README.md) exists and creates one VNet and the subnets you list. It can associate existing security groups, route tables, NAT gateways and a DDoS plan, but creates none of them and no peering; it is not verified end to end. Inspection and egress also need a selected implementation. |
| GR-001: private service access | **Private endpoint and DNS integration**: private access and client resolution | Service and network owners validate service support, endpoint placement, DNS links/resolution and public-access setting. Use the separate [endpoint](../../../infra/terraform/modules/networking/private-endpoint/README.md) and [DNS](../../../infra/terraform/modules/networking/private-dns-zone/README.md) candidates. |
| GR-001/002/003: governance | **Landing zone policy guardrails**: scoped controls and exceptions | Governance and policy owners define assignments and enforcement; `governance/policy-guardrails/` is planned, not present. Controls for individual services are not evidence of landing-zone-wide coverage. |
| GR-002/003: operations | **Landing zone monitoring and cost attribution**: telemetry and allocation | Management and governance owners select destinations, retention, alerting and allocation. A [central monitoring pattern](../../patterns/management/central-monitoring.md) exists as guidance. `management/monitor/` and `governance/cost-management-export/` are planned, not present. |

These names do not establish fixed module boundaries or parameter contracts.
Terraform and policy owners must agree them with the repository owner before
implementation.

Partial VNet controls exist. Run them rather than writing duplicates:

- GR-001: each subnet has a network security group (NSG), except the reserved
  subnets, and default outbound access is off on every subnet. They do not check
  NSG rules, routes, peering, DNS, approved flows, default deny or
  reachability.
- GR-003: the four tag values on the VNet are present and non-empty. They do
  not prove approved values or cost attribution.
- GR-002: no VNet check.

No Azure Policy assignment is created. Read the
[VNet policy notes](../../../infra/policy-as-code/VNet.md) for the resource
types they do not match, and the
[coverage register](../../standards/all-resources/coverage.yaml) for other
services. For every applicable guardrail, trace each control to the actual
resource and behaviour. Landing-zone-wide coverage and assignment are
unverified.

### Workload flows

An NSG filters traffic with allow and deny rules. Its default rules allow
inbound and outbound `VirtualNetwork` traffic. That tag includes
[peered networks and connected on-premises address spaces](https://learn.microsoft.com/azure/virtual-network/service-tags-overview).
The [default rules](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
also allow outbound internet traffic. Network owners must add explicit deny
rules to limit these paths.

1. **User or hybrid ingress:** an external client crosses an approved ingress
   or hybrid connectivity boundary, if required, to an authorised workload.
   The workload owner specifies protocol, authentication and allowed source.
   Network owners must deny unsolicited inbound access with explicit rules.
2. **Spoke to service:** a workload resolves the service name through its
   approved DNS path and connects to a private endpoint for a supported
   service. The service separately authenticates and authorises the workload.
   Disable public network access by default where configurable. Endpoint
   creation alone is not evidence that public access is disabled.
3. **Spoke to spoke or external egress:** only documented flows are allowed.
   When central inspection is required, network owners design forward and
   return routes through the chosen inspection path and validate both
   directions. Direct egress requires an approved exception.
4. **Control and operations:** authorised operators and deployment identities
   make scoped management changes. Telemetry reaches approved destinations.
   Management-plane access, telemetry transport and any required service
   dependencies need their own flow and identity review.

#### Private DNS zones

**Warning:** linking a private DNS zone can break name resolution. Resources of
the same service type that clients reach publicly, but that have private
endpoints elsewhere, can get `NXDOMAIN` (name not found). In a shared hub this
can affect many spokes. Check for such resources before you link a zone. Assess
the Fallback to Internet option case by case. See
[GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
and [private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).

#### Rules and routes for private endpoints

NSGs and user-defined routes (UDRs, your own route entries) do not apply to
private endpoints by default. Where you need either control:

1. Enable
   [private endpoint network policies](https://learn.microsoft.com/azure/private-link/disable-private-endpoint-network-policy)
   on the endpoint's subnet, for NSGs, UDRs or both. The VNet module has no
   input for this setting.
2. To send endpoint traffic through inspection, use a UDR prefix at least as
   specific as the address space of the VNet that holds the endpoint. A
   `0.0.0.0/0` route does not override the endpoint's `/32` route. Where this
   traffic goes through a network virtual appliance (NVA), Microsoft recommends
   source network address translation (SNAT) so that return traffic is
   honoured. The `disableSnatOnPL` tag on the NVA can remove this limitation.
3. Test from a representative client that traffic takes the intended path and
   that denied traffic is blocked.

Check the
[private endpoint limitations](https://learn.microsoft.com/azure/private-link/private-endpoint-overview#limitations)
that apply to these policies. Microsoft lists both NSG and UDR support for
private endpoints as unavailable in some regions, so check yours.

#### Outbound access

For API versions released after 31 March 2026, new VNets default to private
subnets. A private subnet has no
[default outbound access](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access).
The VNet module turns default outbound access off on every subnet unless you set
it otherwise. A repository policy check fails a subnet that turns it on.

Choose and test an explicit outbound method for each subnet that needs one.
Examples are a NAT (network address translation) gateway, or a UDR to a firewall
or network virtual appliance (NVA). The standard requires
[spoke traffic that leaves Azure](../../standards/virtual-network.md) to go
through your approved firewall or appliance with UDRs, unless the design records
another approved egress path. See the
[pattern's default outbound access section](../../patterns/networking/virtual-network.md#default-outbound-access).

**Warning for existing subnets:** a change to or from a private subnet takes
effect on existing virtual machines only after they are stopped and
deallocated. An `Internet` next hop alone cannot replace default outbound
access. Check the outbound method for each route that bypasses inspection.
Plan the outage and have the replacement outbound method working first.

## Workload-specific design decisions

- **Boundaries:** group spokes by workload, environment and trust. Decide
  whether shared services are separate from workload boundaries. Hub
  centralisation reduces duplication but introduces shared dependencies.
- **Identity and data:** prefer supported managed identities and least
  privilege. Where they are not supported, GR-002 requires you to document the
  limitation and an approved fallback. The fallback uses least privilege, keeps
  credentials in an approved managed secret store, restricts access and defines
  rotation and monitoring. Do not embed static keys in code or unprotected
  configuration.
- **Encryption:** verify service encryption at rest and encrypted internal and
  external transport, with TLS 1.2 or higher where supported and required by the
  approved baseline. Customer-managed keys are conditional on requirements and
  service support. Assign key recovery and rotation before adoption.
- **Exceptions:** for unsupported private endpoints, required public access,
  direct egress or an unmet encryption baseline, document the reason,
  compensating controls, accountable approver and review or expiry date.
- **Recovery and operations:** shared DNS, routes, inspection and connectivity
  can affect multiple spokes. Microsoft recommends
  [availability zones](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke)
  for hub services that support them. Check regional support. Owners must agree
  availability design, capacity, monitoring, recovery order, escalation and
  tested restoration against workload targets. No redundancy or failover is
  implied here.
- **Cost and performance:** shared services can reduce duplication but add
  inspection latency, capacity constraints and shared costs. Measure traffic
  and allocate costs. Select SKUs and scaling only after requirements and
  regional support are known.

### Cost drivers and limits

Price these for your design. No prices were checked here.

- Peering traffic, charged for ingress and egress. With gateway transit
  (spokes using the hub's gateway), peering charges also apply on the spoke.
- Private endpoints and private DNS.
- Inspection, outbound resources and gateways.
- Log collection and storage.

Check the current
[networking limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits#azure-networking-limits)
for peerings per VNet, routes per route table, and private endpoints per VNet
and across peered VNets.

Azure Cost Management
[cost allocation](https://learn.microsoft.com/azure/cost-management-billing/costs/allocate-costs)
can redistribute shared costs, with limits:

- It supports only Enterprise Agreement and Microsoft Customer Agreement
  (Enterprise or online) customers.
- Creating or managing a rule needs an Enterprise Administrator (Enterprise
  Agreement) or billing account owner (Microsoft Customer Agreement).
- It does not support purchases, including reservations and savings plans.

### Monitoring signals

No diagnostics or alerts are configured. Owners must define signals for:

- changes to VNets, subnets, rules, routes and peering
- peering and gateway connection state
- address capacity
- outbound connectivity failures
- unexpected allowed or denied flows
- policy compliance and cost

For flow telemetry, use
[virtual network flow logs](https://learn.microsoft.com/azure/network-watcher/vnet-flow-logs-overview).
[NSG flow logs retire on 30 September 2027](https://learn.microsoft.com/azure/network-watcher/nsg-flow-logs-overview)
and new ones can no longer be created.

### Removing a spoke

This order is a recommendation, not tested and not from Microsoft guidance.

**Warning:** removing connectivity or a VNet can stop workloads. Deleting
resources can destroy data.

1. Get the workload owner's authorisation. Confirm dependants, and the data,
   logs and state to retain.
2. Remove the spoke's private endpoints and DNS records and links that nothing
   else uses.
3. Remove routes and rules in the hub and other spokes that refer to the spoke.
4. Remove the peering on both sides.
5. Remove access, then the VNet and remaining resources through a reviewed plan.
6. Confirm that other spokes still pass their path tests.

## Security and threat model

This table covers workload risks for this design. It is not a formal threat
model, and no risk is accepted. The platform design has its own
[security and threat model](hub-spoke-platform.md#security-and-threat-model).

| Threat | Mitigation | Owner | Test |
| --- | --- | --- | --- |
| Lateral movement between spokes or from on-premises | Explicit NSG deny rules; peer spokes directly only for approved flows | Network and security owners | Denied paths fail from peered and connected clients |
| Hub compromise or unauthorised hub change | Least-privilege management access; monitor changes | Identity and network owners | Access review; test that unauthorised changes are refused and alerted |
| DNS tampering or a wrong zone link | Restrict who can change zones and links; run the `NXDOMAIN` check | Network and DNS owners | Resolve names from representative clients; review zone changes |
| Data exfiltration through egress | Private subnets, approved outbound method, inspection where required | Network and security owners | Unapproved destinations are unreachable; direct paths are tested |

## Well-Architected Framework alignment

This is a recommended workload-level assessment, not evidence of compliance. See
the [five pillars](https://learn.microsoft.com/azure/well-architected/pillars).

| Pillar | Design response | Trade-off or outstanding work |
| --- | --- | --- |
| Reliability | Identify shared hub, DNS and connectivity failure domains. | Set recovery targets, design redundancy and test failure and restoration. |
| Security | Apply GR-001 and GR-002, least privilege and service authorisation across boundaries. | Verify service support, actual paths, policy coverage and exceptions. |
| Cost Optimization | Apply GR-003 and attribute shared costs. | Select budgets and allocation rules; tags alone do not ensure attribution. |
| Operational Excellence | Assign platform and workload ownership, telemetry and change procedures. | Build runbooks, alerts, escalation and evidence collection. Rehearse the [VNet](../../runbooks/virtual-network.md) and [hub-spoke](../../runbooks/hub-spoke-platform.md) runbooks with the workload. |
| Performance Efficiency | Size shared paths using workload traffic and latency requirements. | Benchmark inspection, DNS and service paths; review capacity and limits. |

## Alternatives and variants

| Alternative | When it may fit | Trade-off |
| --- | --- | --- |
| Separate workload networks without a shared hub | Few isolated workloads with little shared connectivity | Less central dependency, but shared services and operations may be duplicated. |
| Hub-spoke with inspection or hybrid connectivity | Required by flow, security or connectivity needs | Added cost, routing complexity and central failure modes; validate product and capacity choices. |
| [Azure Virtual WAN](virtual-wan-platform.md) | You want Microsoft to manage the hub infrastructure | Less control than a customer-managed hub, for example over NVA deployment and which NVAs are supported. Compare cost, subscription limits and isolation. |
| [Azure Virtual Network Manager](https://learn.microsoft.com/azure/virtual-network-manager/overview) to manage the topology | Many VNets need central connectivity, route or security rule management | Adds a service cost; compare it with the time saved. Evaluate it for your size and complexity. |
| Public service access by exception | Private connectivity unsupported or a justified requirement exists | Exposure and compensating controls need explicit approval and periodic review. |

## Deployment composition

The only cross-domain composition location is
[`infra/terraform/environments/reference-landing-zone/`](../../../infra/terraform/environments/reference-landing-zone/README.md).
It creates a hub and spokes in one subscription and region. It accepts
existing security groups and route tables. The [Azure test](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)
checked peering configuration and drift without sending traffic. A design
across subscriptions needs a different provider and access configuration.

Future composition should connect independently owned, flat modules without
sibling module calls. Each module uses the provider it requires. The VNet module
wraps an Azure Verified Module on AzAPI.

Operators must supply approved region, subscription scope at runtime, address
plan, routing and DNS decisions, identity and access, tags, state and
service-specific inputs. No tenant identifiers, addresses or credentials belong
in this document or source control.

The base root omits service endpoints and DNS. Its optional private-connectivity candidate adds selected registry endpoints and DNS. Governance and monitoring remain external. Test each consumer path before onboarding.

## Workload validation checklist

- [ ] Confirm requirements, owners, region, quotas, address allocation and
  approved flow matrix. Record decisions and exceptions.
- [ ] Verify DNS and private endpoint support, public-access settings,
  service authentication, permitted and denied paths, and return routing
  from representative clients.
- [ ] Check for `NXDOMAIN` impact before each private DNS zone link.
- [ ] Where NSGs or UDRs must apply to private endpoints, verify the subnet's
  network policies and the actual path.
- [ ] Verify each subnet's explicit outbound method, where one is needed.
- [ ] Verify encryption, TLS, identity, effective tags and cost attribution.
  Document exceptions and ownership.
- [ ] Test shared-service failure, recovery, monitoring, capacity and
  operational handover against agreed targets.
- [ ] Verify pattern contracts, implementation, tests and each applicable
  Checkov, OPA/test and Azure Policy mapping and assignment. Record gaps.
- [ ] Review all five pillars, linked guidance and current Microsoft Learn
  documentation. Record service-specific evidence before deployment.

## Limitations and operational responsibilities

| Owner | Responsibility |
| --- | --- |
| Network platform owner | Operates connectivity, routes, DNS and shared capacity |
| Workload owners | Maintain flows, service access and recovery requirements |
| Identity and security owners | Review access and data protection |
| Governance owners | Maintain policy, exceptions and tag allocation |
| Management owners | Maintain monitoring and escalation |

Agree hand-offs and support coverage before use. Service capabilities and
control coverage vary. The 11 December 2026 Azure component tests verified the
standalone [Virtual Network](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)
and base [hub-spoke peerings](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)
(including OPA and Checkov plan checks), while Azure Policy assignments,
workload traffic and end-to-end landing zone behaviour remain untested.

## Current all-resource applicability

The [coverage register](../../standards/all-resources/coverage.yaml) records automated target types and remaining checks.
The dispositions below assess this design. A pilot check for another service supplies no evidence here.
Owners retain results with the reviewed revision. No new assignment, exception or acceptance is recorded.

| Guardrail | Disposition, owner and evidence |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Applies to management and supported workload callers. Identity owners verify intended and denied access, credential fallback and retirement. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | Applies to administrators, automation and dependency grants. Security owners review effective scopes, elevation, separation of duties and denied operations. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Conditional on keys, secrets, certificates and protected state. Security owners verify custody, rotation and recovery for each dependency. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Applies to security and change events. Operations owners verify destination delivery, retention, denied-operation records and alert receipt. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to network configuration, approved flows and dependency records. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Conditional on client or appliance images. Compute owners verify image provenance, support, patching and vulnerability findings. This profile does not create a guest image. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to network configuration, approved flows and dependency records. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

## Current composition and historical evidence

The [landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) has a base peering profile and optional inspection and registry private-connectivity candidates.
The [hub-spoke pattern](../../patterns/networking/hub-spoke-platform.md) is buildable, with an untested operating procedure.
The optional inspection path selects forwarding for its named spokes. [HUB-STD-007](../../../infra/policy-as-code/opa/vnet/HUB_STD_007.rego) still rejects forwarding.
Stop on that denial. Neither an exception reference nor a mock test resolves it.
Private connectivity composes selected endpoint and DNS resources, not a generic resolver or proof of consumer access.
Use the [foundation model](../../models/hub-spoke-foundation.yaml) for its recorded topology and requirement links.

The historical 11 December report is a reported observation, not a reproduction result at this revision.
Its recorded `3e43832` tree lacks the hub-spoke test-kit path. The pattern records this provenance limit.
Preserve that report, and obtain a reproducible harness revision and scoped results before relying on it as current completion evidence.
No traffic, inspection, gateway or recovery result is added here.

## Related artefacts and Microsoft Learn sources

- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md);
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md),
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md);
  [virtual network standard](../../standards/virtual-network.md).
- [Hub-and-spoke platform](hub-spoke-platform.md),
  [private service connectivity platform](private-service-connectivity-platform.md),
  [network security inspection platform](network-security-inspection-platform.md),
  [NAT Gateway platform](nat-gateway-platform.md),
  [hybrid connectivity platform](hybrid-connectivity-platform.md).
- [Networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).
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
  [resource standard](../../standards/virtual-network.md).
