---
type: reference-architecture
maturity: guidance
sources_checked: '2026-12-10'
review_by: 2027-06-08
---

# Hub-and-spoke networking platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Peering configuration tested in Azure. No traffic tests. |
| Version | 0.1 |
| Domain | Networking; security, governance and management dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-12. Checked topology, peering, outbound access, Terraform and the recorded Azure test. |

## Business need and platform outcome

This design shares network services between networks that separate teams manage.
In it:

- A **virtual network (VNet)** is a private network in Azure.
- The **hub** is a VNet in one region that holds shared network services.
- A **spoke** is a consumer's own VNet that uses those services.
- **Peering** is a direct link between two VNets.
- Peering is **not transitive**. Two spokes peered to one hub cannot reach each
  other through it unless you also build a route and a forwarder.

Use it if several networks need the same shared services and a team can run
them. The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
creates one hub, spokes, their listed subnets and both directions of each
peering in one subscription and region. The base profile creates no routes, firewall or gateway. Optional inspection and private-connectivity candidates add selected resources. [Start here](#start-here) gives the order of work.

The [programme](../../../COVERAGE.md) requests a reusable hub-and-spoke platform
capability. The intended outcome is a shared connectivity contract for
separately managed consumer networks. It is not a workload solution or a promise
of connectivity. Business sponsor, targets and acceptance are unverified.

## Start here

Read these warnings before you change a network that is in use:

- **No internet egress by default.** The VNet module turns
  [default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
  off, which makes each subnet private. A workload that needs to reach public
  endpoints needs an outbound method that you choose.
- **Existing virtual machines:** a change to or from a private subnet takes
  effect on them only after they are stopped and deallocated.
- **A route with next hop `Internet`** provides no outbound translation.
  In a private subnet, check that each destination has an explicit outbound
  method. A more specific internet route can bypass a firewall default route.
- **Deleting a peering** stops traffic between the two VNets.
- **Peered networks are open by default.** See [Topology and flows](#topology-and-flows).

### Who you need

These are generic roles. Your organisation appoints the people.

| Role | Ask for | When |
| --- | --- | --- |
| Network owner | Region, non-overlapping address space with room to grow, topology, peering and routes | Before step 1 |
| Security owner | Approved flows, deny rules, egress and inspection choice, encrypted transport | Before step 3 |
| Platform or landing-zone owner | Subscriptions, resource groups, quotas, naming | Before step 2 |
| Identity owner | Least-privilege deployment and operator access | Before step 2 |
| Governance and FinOps (cloud cost management) owners | Tag values, policy scope, budget and cost allocation | Before step 2 |
| Operations owner | Monitoring, log retention, support hours, recovery targets | Before step 6 |
| Consumer (spoke) owner | Destinations, protocols, ports, capacity, support contacts, test clients | At onboarding |

### Build order

1. Collect the inputs above and make the [decisions](#technical-design-and-decisions).
   Done when each has a named owner.
2. Record each spoke owner, address allocation and approved flow list before
   peering (HUB-STD-024). Prepare the resource groups and protected remote
   state. The reference landing zone has no backend block.
3. Supply an existing network security group (NSG) for each non-reserved
   subnet. Set [allow and deny rules](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
   before you connect the networks. Include the hub in the review.
4. Review the plan for the reference landing zone. Check every range and
   both directions of each peering against the flow list. Stop on a policy
   denial. Apply the reviewed plan with no workloads in the new spokes.
5. [Verify each peering](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-manage-peering).
   Check both sides show `Connected` and allow virtual network access.
   Keep each peering in one state (HUB-STD-029).
6. Configure the selected services and
   [create routes](https://learn.microsoft.com/azure/virtual-network/manage-route-table)
   for both directions. The root accepts existing route tables through
   `route_table_id`. Only the underlying VNet module accepts `nat_gateway_id`.
   A spoke can use a [hub NAT gateway](nat-gateway-platform.md) through a
   hub firewall or appliance. Peering alone cannot share the gateway.
   Turn on [logging and alerts](#operating-model-and-consumer-lifecycle).
7. Run [the verification](#verify-that-it-works) with test clients. Keep
   workloads out until the approved, denied and bypass tests pass.

**Check the peering settings before choosing a path.** The root applies the
base forwarding and gateway options to spokes. Optional inspection selects forwarding for its named spokes. Its Open Policy Agent
(OPA) checks require [network access](../../../infra/policy-as-code/opa/vnet/HUB_STD_002.rego)
and reject [forwarded traffic](../../../infra/policy-as-code/opa/vnet/HUB_STD_007.rego)
and [gateway transit or remote gateways](../../../infra/policy-as-code/opa/vnet/HUB_STD_008.rego).
A documented need under the [hub standard](../../standards/hub-spoke-platform.md)
does not override these checks. Resolve the policy and implementation gap
before deploying a path that needs those settings.

Use the [VNet runbook](../../runbooks/virtual-network.md#add-or-change-a-subnet-or-connection)
for changes to a VNet. Use the [hub-spoke runbook](../../runbooks/hub-spoke-platform.md)
for peerings, route tables, rules and recovery. It is untested.

## Applicability and boundaries

Use where multiple networks need shared services and a team can operate the
shared dependency. Isolated networks may be simpler where sharing is not
needed. This reference recommends a regional hub and consumer spokes. It does
not specify applications, hybrid, ingress, firewall product, multi-region
recovery or workload-level network design.

Related designs cover some of those topics:

| Topic | Design |
| --- | --- |
| Private endpoints and DNS | [Companion platform design](private-service-connectivity-platform.md) |
| On-premises connection over VPN or ExpressRoute | [Hybrid connectivity](hybrid-connectivity-platform.md) |
| Firewall and traffic inspection | [Network security inspection](network-security-inspection-platform.md) |
| Outbound internet from private subnets | [NAT Gateway](nat-gateway-platform.md) |
| Microsoft-managed hub | [Virtual WAN](virtual-wan-platform.md) |

Assume the network owner can reserve non-overlapping address space, including
growth and connected networks. Assume consumers supply approved flows and
capacity demands. Landing-zone (the prepared Azure environment that workloads
are placed in), identity and monitoring owners must supply their dependencies.
Regions, quotas, address allocation, ownership and service support are
unverified. Failure to confirm them blocks a reliable deployment design.

### Platform service contract

RTO (recovery time objective) is how long recovery may take. RPO (recovery point
objective) is how much data loss is tolerable. SLO means service level objective.

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended spoke onboarding, peering and documented route/flow exchange. Interface versions and eligible consumers TBD. | Network and consumer owners; agreement unverified. |
| Variants and prerequisites | Regional hub with optional shared connectivity or inspection. Reserved addresses, approved region, identity and flow matrix (list of allowed flows) required. Supported variants TBD. | Network owner; inputs unverified. |
| Service expectations | Availability, support hours, latency, throughput, RTO, RPO and change notice TBD. No service commitment. | Platform owner and consumer agreement unverified. |
| Ownership and boundaries | Platform would operate hub and agreed shared paths, including the agreed egress method. Consumers own spoke requirements and workload controls. Enterprise teams supply identity, governance and telemetry. | Accountable teams and escalation unverified. |

## Requirements and traceability

The following are design-scoped responses to the request and existing
guardrails, not newly approved enterprise requirements. Acceptance criteria
are TBD unless explicitly stated. The guardrails are:

- GR-001: network isolation and approved flows.
- GR-002: encryption and Transport Layer Security (TLS).
- GR-003: four cost tags (`cost_centre`, `owner`, `environment`,
  `data_classification`).

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| HSN-SRC-001 | [Programme](../../../COVERAGE.md), first networking topic and platform viewpoint | Repository, 2026-12-08; business requirements unverified. |
| HSN-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here. |
| HSN-SRC-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (architecture decision record) and [workload design](hub-spoke-landing-zone.md) | Recommended ADR dated 2026-12-07; design 0.1, not acceptance. |
| HSN-SRC-004 | [Microsoft hub-spoke topology](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke) | Describes regional hubs, spokes, central shared services and optional connectivity, not automatic transitive connectivity. Checked 2026-12-12 for peering and topology. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| HSN-REQ-001 | Offer a bounded shared-network interface (HSN-SRC-001, 003). | Consumer contract and topology approval TBD. | HSN-DEC-001, 004; [VNet pattern](../../patterns/networking/virtual-network.md). | Peering settings checked. Network owner to verify consumer onboarding and traffic. |
| HSN-REQ-002 | Limit ingress, egress and inter-segment paths to documented needs (HSN-SRC-002). | GR-001 flow matrix and permitted/denied paths; actual approvals TBD. | HSN-DEC-002, 004, 005; separately managed routes and rules. | Test both directions, including bypass; network and security owners; no evidence. |
| HSN-REQ-003 | Protect applicable transport and account for shared resources (HSN-SRC-002). | GR-002 approved transport; GR-003 four tag keys, approved values TBD. | HSN-DEC-002, HSN-DEC-003; VNet pattern. | TLS, effective tags and allocation unverified; security and governance owners. |
| HSN-REQ-004 | Operate and recover shared connectivity (HSN-SRC-001). | SLO, support and recovery targets TBD. | HSN-DEC-001; operating model. | Failure and restoration exercises unverified; operations owner. |
| HSN-REQ-005 | Manage capacity, performance and cost (HSN-SRC-001). | Traffic, latency, headroom and budget TBD. | HSN-DEC-003. | Load and cost measurements missing; network and FinOps owners. |

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and existing links | Owner and verification |
| --- | --- | --- | --- | --- |
| HSN-REQ-001–005 and HSN-DEC-001–005 | This design 0.1 | Request and guardrails above; approval and canonical requirements record unverified. | See requirements and deployment tables. | Network owner to confirm. |
| ADR-0001 | 2026-12-07 | [ADR record](../../standards/decisions/0001-hub-spoke-private-link-networking.md), Recommended; decision-maker and acceptance unverified. | HSN-DEC-001–002; not an accepted decision. | Architecture owner to review. |
| VNet pattern and implementation | Pattern 0.1; working-tree revision unverified. | [Pattern](../../patterns/networking/virtual-network.md), buildable; [module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [single-service root](../../../infra/terraform/examples/virtual-network/README.md) exist. | HSN-REQ-001, 003; no end-to-end topology. | Repository and engineering owners record tested revision. |
| GR-001–003 and test evidence | Guardrail files and [VNet control notes](../../../infra/policy-as-code/VNet.md); revisions unverified. | Guardrails are intent; code and any local test results are separate evidence. | HSN-REQ-002–003; lifecycle table below. | Policy owner to test and record command, date and revision. |

## Platform architecture

### Topology and flows

Each spoke needs two peering resources. The solid arrows show the direction
of each peering resource. Dashed arrows show optional traffic paths.

```mermaid
flowchart TB
  subgraph region["One Azure region and subscription"]
    h["Regional hub VNet"]
    a["Spoke A VNet"]
    b["Spoke B VNet"]
    fw["Firewall or appliance in the hub"]
    h -->|"Peering pair A"| a
    h -->|"Peering pair B"| b
    a -.->|"Routed egress"| fw
    b -.->|"Routed egress"| fw
  end
  fw -.->|"Approved destinations"| internet["Internet"]
```

Each solid line represents two peerings created by the landing zone root, one in each direction. The optional egress path
needs separate routing, forwarding and inspection controls. The diagram
omits hybrid access, DNS and management traffic.

The Microsoft source (HSN-SRC-004) describes regional hubs and spokes with
central shared services and optional network connectivity. The local
recommendation is to start with this topology where shared operation is
justified.

**Peering or a shared hub does not make spoke-to-spoke traffic transitive.**
Design a permitted path and its forward and return routes, then validate it and
the denied alternatives.

**Directly peered networks are open by default, including hub to spoke.**
[Full connectivity is the default](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-peering-overview#connectivity).
The default NSG rules allow traffic within the
[`VirtualNetwork` service tag](https://learn.microsoft.com/azure/virtual-network/service-tags-overview#available-service-tags).
That tag includes peered networks, connected on-premises networks and prefixes
used in user-defined routes. To meet GR-001, add approved allow rules, then deny
rules that are evaluated before the default allow rules. Azure Virtual Network
Manager security admin rules are another way to enforce a deny. The module
requires an NSG on non-reserved subnets but adds no rules. The example root's
NSG has Azure's default rules only.

1. A consumer requests a spoke connection. It supplies boundaries, address
   allocation, required destinations, protocols and support contacts.
2. The platform operator configures only the agreed peering, routing and
   security dependencies. Optional inspection and the egress method need
   explicit selection. DNS and private service flows are external interfaces.
   Default Azure name resolution does not resolve names across peered VNets.
3. Authorised operators change management resources. Monitoring and governance
   consume separately configured signals. These control flows have their own
   identity and network boundaries.

The [11 December Azure run](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)
created three VNets, three subnets and four peerings. It detected and
corrected a change to forwarded traffic. It sent no traffic, so it cannot
establish isolation, inspection or reachability.

### Components, standards and interfaces

The [Virtual Network resource standard](../../standards/virtual-network.md)
applies to the hub and every spoke.

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Hub and spoke VNets | Shared and consumer network boundaries; HSN-REQ-001–002 | Address plan, subnets and separate peering; [VNet pattern](../../patterns/networking/virtual-network.md) covers only one VNet and its subnets. | Network owner recommended; integrated design unverified. |
| Routing, rules and optional inspection | Govern paths; HSN-REQ-002–004 | Approved flow matrix, forward/return routes, rule and egress ownership. | Network and security owners; implementation unverified. |
| DNS and private endpoints | External service connectivity; HSN-REQ-001–002 | [Companion design](private-service-connectivity-platform.md); service owner and client resolution dependencies. | Network and service owners; no tested integration. |
| Identity, telemetry and cost | Access and operation; HSN-REQ-003–005 | Scoped management access, alerts, tags and allocation. | Enterprise owners; contracts unverified. |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement, region, resource groups and state | Enterprise supplies scope; platform manages shared resources; consumer supplies spoke needs. | [Hub and spoke composition](../../../infra/terraform/environments/reference-landing-zone/README.md). One subscription and region. |
| Identity | Management and operational access | Identity team supplies access; platform and consumers review roles. | Assignments and tests unverified. |
| Networking | Address plan, DNS, paths and external connections | Network team reserves space and shared paths; consumers approve flows. | Route, DNS and reachability evidence missing. |
| Governance | GR-001–003, policy scopes and exceptions | Governance and security owners review; consumers document needs. | Control coverage and assignments incomplete. |
| Monitoring | Signals, retention, alerting and incidents | Operations supplies monitoring; consumers supply escalation and impact. | Service levels TBD. Untested [VNet](../../runbooks/virtual-network.md) and [hub-spoke](../../runbooks/hub-spoke-platform.md) runbooks exist. |

## Technical design and decisions

These are recommendations for review, not accepted decisions. Reconcile this
platform view with the [existing workload design](hub-spoke-landing-zone.md).
That design composes workload concerns. This document owns shared interfaces and
platform validation. Neither supersedes ADR-0001.

Decide these before you build:

| Question | Options and when each fits | Starting point |
| --- | --- | --- |
| How do spokes reach each other? | **Not at all**: no approved flow. **Through a hub firewall or appliance**: you need central control or inspection. It adds a hop. **Direct peering**: low latency or high throughput between low-risk spokes. It bypasses the hub. Microsoft recommends limiting it to the same environment and workload. | No path until a flow is approved. |
| How does traffic leave Azure? | **Hub firewall or appliance**: central egress control. **NAT gateway** on the spoke subnet: stable outbound addresses, with no filtering by destination. **Other explicit method** (load balancer outbound rules, public IP): a recorded need. | [VNET-STD-006](../../standards/virtual-network.md): route through the approved firewall or appliance unless the design records another approved path. |
| Is other traffic inspected? | Yes, where an approved flow requires it. No, where NSG rules meet the requirement. | Inspect only when required. |
| Which peering settings? | **Allow forwarded traffic**: traffic arrives through an appliance or another network. **Hub gateway**: hub allows gateway transit, spoke uses the remote gateway, and the peerings allow forwarded traffic. A spoke with its own gateway cannot use the remote one. | Off unless the path needs it. |
| What goes in the hub? | Only shared network services: firewall, gateway, DNS and remote access, each when selected. | Workloads stay in spokes. |
| How big is the address space? | No overlap with Azure or on-premises networks, with room to grow. Microsoft recommends at least `/26` for `GatewaySubnet` and for `AzureFirewallSubnet`. | Network owner supplies the plan. |
| Who owns user-defined routes? | The network owner names one owner for each route table, and one Terraform state manages it. | Owner unverified. |

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| HSN-DEC-001 | HSN-REQ-001, 004 | One hub in each region that has workloads, with spokes connected to the same-region hub. Reduces duplication but introduces shared failures. | Recommended; [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) Recommended; HSN-SRC-004. | Network/architecture owners unconfirmed. |
| HSN-DEC-002 | HSN-REQ-002–003 | Explicit paths, rules and encrypted transport; optional inspection only when required. More control adds operational complexity and possible latency. | Recommended; GR-001/002; no path evidence. | Network/security owners unconfirmed. |
| HSN-DEC-003 | HSN-REQ-003–005 | Plan address and shared-service capacity, apply cost metadata and measure usage. Headroom costs money; no fixed SKU or target. | Recommended; GR-003; measurements missing. | Network/FinOps owners unconfirmed. |
| HSN-DEC-004 | HSN-REQ-001–002 | Record the spoke-to-spoke method, peering settings and route table ownership for each spoke. | Recommended; HSN-SRC-004; no path evidence. | Network owner unconfirmed. |
| HSN-DEC-005 | HSN-REQ-002, 004–005 | Record an explicit egress method and its owner for each subnet that needs one. A hub firewall gives central control but is a shared cost and dependency. | Recommended; VNET-STD-006; no egress evidence. | Network/security owners unconfirmed. |

Exceptions require scope, reason, risk, compensating controls, accountable
approver, review or expiry and evidence. None is approved here.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Independent networks | HSN-REQ-001, HSN-DEC-001 | Little shared connectivity. | Less common failure exposure; duplicates shared operations. |
| Hub with explicit inspection or [hybrid connection](hybrid-connectivity-platform.md) | HSN-REQ-002, 004, HSN-DEC-002 | Approved requirements demand it. | Extra dependency, cost and route complexity; product and capacity unverified. |
| Multiple regional hubs | HSN-REQ-004, HSN-DEC-001 | Workloads are in more than one region. | Microsoft recommends a hub in each region, with only same-region spokes. Record any deviation. Inter-region dependencies and recovery need a separate decision and test. |
| [Virtual WAN](virtual-wan-platform.md) (Microsoft-managed hub) | HSN-REQ-001, 004, HSN-DEC-001 | You want Microsoft to manage the hub infrastructure. | Not selected here. Microsoft lists cost, subscription limits, workload isolation and flexibility as benefits of a customer-managed hub. |
| [Azure Virtual Network Manager](https://learn.microsoft.com/azure/virtual-network-manager/overview) (central management of many VNets) | HSN-REQ-001–002, HSN-DEC-004 | Many spokes make peering, routes and rules hard to manage by hand. | Microsoft recommends evaluating it. Compare its cost with the time saved. Not assessed here; no code exists. |

## Security and threat model

Assets include address plans, routes, management permissions and consumer
traffic. Trust boundaries are operator-to-management, hub-to-spoke,
spoke-to-spoke and external-to-platform. No formal threat model or risk
acceptance was identified. The security owner is to lead the assessment.

Microsoft also recommends
[DDoS (distributed denial of service) Protection](https://learn.microsoft.com/azure/ddos-protection/ddos-protection-overview)
on any perimeter VNet. The security owner decides this from risk and cost.

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| HSN-THR-001: unintended lateral or egress path | HSN-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Network/security owners add explicit deny rules over the open peering defaults, then approved allows and routes, including return paths. | Allowed, denied and bypass tests unverified. | Residual exposure and acceptance unverified. |
| HSN-THR-002: privileged change or traffic disclosure | HSN-REQ-003, GR-001 and [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Identity owner scopes management access; consumers protect transport; monitor changes. | Access and transport tests unverified. | Owners and acceptance unverified. |
| HSN-THR-003: shared hub failure or saturation | HSN-REQ-004–005 | Network operations assesses capacity, dependencies and recovery. | Load, failure and restoration tests missing. | Recovery risk and acceptance unverified. |

## Pattern selection

The [pattern catalogue](../../pattern-catalogue.md) lists the
[hub-and-spoke pattern](../../patterns/networking/hub-spoke-platform.md) as buildable. The historical Azure report covers part of the pattern, subject to the provenance limit below.
Firewall, hybrid and NAT Gateway candidate patterns exist. Their scope and Azure verification remain limited.

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| HSN-REQ-001–003 | [VNet golden component](../../patterns/networking/virtual-network.md), buildable. | One VNet and its listed subnets, not a hub-spoke deployment. | IPv4 address space, tags, existing resource group and supplied security groups; peering, routes and rules external. |
| HSN-REQ-001–002 | [Private Link pattern](../../patterns/networking/privatelink-standard.md), guidance only. | Private access to Azure services with private DNS. | The hub-spoke test did not exercise this pattern. Endpoint and DNS candidates exist. Integrated policy and Azure path evidence remain incomplete. |
| HSN-REQ-002, 004 | [`networking-hubspoke-standard`](../../patterns/networking/hub-spoke-platform.md): buildable. The reference landing zone root composes its VNets and peerings. Its [test kit](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md) passed one Azure test run on 2026-12-11 (plan, policy checks, apply, as-built checks and one drift fix). It sent no traffic and built no route table, firewall or DNS design. Firewall, NAT Gateway and hybrid candidates exist. See their current pattern contracts. | Platform owns path and recovery integration. | Network/engineering owners must define contracts, controls and tests. |
| HSN-REQ-005 | No shared capacity or cost pattern identified. [Central monitoring](../../patterns/management/central-monitoring.md) covers shared logs and alerts. | Platform measures and allocates shared usage. | FinOps and operations owners to agree measures and evidence. |

## Well-Architected Framework and evidence

Assessment is a design lens, not certification. HSN-SRC-004 supports the
hub-spoke context. Unless a row says Microsoft recommends it, a choice or gap is
a local recommendation, not a Microsoft mandate.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | HSN-REQ-004, HSN-DEC-001; HSN-SRC-004. | Shared failure domains; recovery targets and tests missing. Microsoft recommends availability zones for hub services that support them. | [Hub-spoke](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke). |
| Security | HSN-REQ-002–003, HSN-DEC-002; GR-001/002. | More controls and inspection increase complexity; tests missing. Microsoft recommends explicit NSG deny rules. | HSN-SRC-004. |
| Cost Optimization | HSN-REQ-003, 005, HSN-DEC-003; GR-003. | Shared charges need allocation; budgets TBD. See the cost drivers below. | [Virtual network cost principles](https://learn.microsoft.com/azure/virtual-network/virtual-network-cost-optimization). |
| Operational Excellence | HSN-REQ-004, HSN-DEC-001; contract above. | Central team and incident hand-offs unconfirmed. | HSN-SRC-004; a [VNet runbook](../../runbooks/virtual-network.md) and an untested [hub-spoke runbook](../../runbooks/hub-spoke-platform.md) exist. |
| Performance Efficiency | HSN-REQ-005, HSN-DEC-003. | Shared paths may bottleneck; measure latency and capacity. | Service limits and regional availability unverified. |

Cost drivers to estimate, per region. Each extra regional hub repeats the hub
charges. No prices are given here.

| Driver | Charge type |
| --- | --- |
| [Peering](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-peering-overview#pricing) data in and out, including between regions | Per volume. Gateway transit traffic is also charged as peering on the spoke. |
| [Azure Firewall](https://learn.microsoft.com/azure/firewall/choose-firewall-sku) or an appliance | Azure Firewall: fixed hourly charge plus data processed. Appliance charges depend on the product. |
| [VPN gateway](https://learn.microsoft.com/azure/vpn-gateway/vpn-gateway-about-vpngateways) or ExpressRoute | VPN gateway: fixed hourly charge plus data transfer. Check ExpressRoute pricing. |
| NAT gateway | Fixed hourly charge plus data processed. |
| Public IP addresses | Fixed hourly charge each. |
| DNS services, DDoS Protection, flow logs and log ingestion | Check current pricing. Firewall logs can be large. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review address, flow, access and connectivity requests. Check that deny rules cover the new peering. | Provide approved needs, owners and representative test clients. | Contract, criteria and runbook unverified. |
| Operations | Monitor routes, rules, capacity and incidents; coordinate recovery. | Report impact, maintain workload flows and validate recovery. | Alerts, support hours, recovery exercise and handover missing. |
| Change and transition | Assess affected consumers, interfaces, control drift and versions; communicate, stage and define rollback triggers. | Review dependencies and test paths. | Migration, rollback feasibility and approval unverified; stop and escalate if rollback is unsafe. |
| Exceptions and deprecation | Record approvals, review dates and recommended retirement notice. | Accept risk through accountable authority and migrate. | No exception, schedule or support period agreed. |
| Offboarding | Remove approved connectivity and access; review retained records and state. | Authorise removal and confirm dependencies are gone. | Disposal, evidence and ownership unverified. |

Set up this logging before consumers connect. Your organisation supplies
retention and who may read the logs.

- Turn on [virtual network flow logs](https://learn.microsoft.com/azure/network-watcher/vnet-flow-logs-overview)
  (VNET-STD-004). The example root's `flow_log` is off unless you supply it. Do
  not create new NSG flow logs, which are retiring on 30 September 2027.
- Create [activity log alerts](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-create-activity-log-alert-rule)
  for route, NSG and peering changes.
- Turn on diagnostic settings for the firewall, gateway and other hub services
  you deploy.

### Failure and recovery

These effects follow from the design and are not tested. Recovery needs a
recorded configuration to redeploy from. Code covers the base networks and peerings plus scoped optional candidates. Keep protected state and recovery records for every dependency.

| Failure | Likely effect | Recovery |
| --- | --- | --- |
| Hub firewall or appliance unavailable | Traffic routed to it stops, including egress and spoke-to-spoke paths. | Restore or redeploy it from code and state. Check that route next hops still match its address. |
| Wrong route or rule change | Loss of connectivity, or a path that bypasses inspection. NSG changes affect new connections only, so existing sessions continue. | Reapply the last approved version, then rerun the verification. |
| Peering removed | The two VNets can no longer communicate over it. | Recreate both directions, then check for `Connected`. |
| Region lost | The regional hub and its spokes are unavailable. | Needs a separate multi-region recovery design, which this one does not provide. |

Check these limits and capacities against your design before use. See
[Azure networking limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits#azure-networking-limits).

- Peerings per VNet.
- [Routes per route table](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview#custom-routes):
  two Microsoft pages disagree (checked 2026-12-10). The user-defined routes page gives 400 by
  default and up to 1,000 with Azure Virtual Network Manager routing. The subscription and service
  limits page gives 1,000. Record the limit that applies (HUB-STD-027).
- Firewall or appliance throughput and outbound connection ports.
- Gateway throughput.

## Deployment and guardrails

| Requirement ID | Pattern and component | Deployment root | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| HSN-REQ-001, 003 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md); one VNet and its listed subnets only. | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md). The root cannot attach a route table or NAT gateway, so call the module directly for either. | Existing resource group, IPv4 allocation, region, tags, authorised identity and protected backend; Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root; component tested at commit `b7f4148`. | [VNet test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) detected and corrected default outbound access drift. No path test. |
| HSN-REQ-002, 004–005 | Base hub, spokes and peerings, with optional inspection and private connectivity. Monitoring and recovery remain external. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) calls the VNet module and creates the peerings. | Operators must agree state ownership, locking, backup, no local-state fallback and no duplicate resource management. | The historical report records selected HUB-STD-002, 007 and 008 observations, subject to the harness provenance limit below. Engineering and operations still need to test traffic and recovery. |

Cross-domain composition belongs only in the reference landing zone. Modules
remain flat and do not call siblings. Coordinate implementation and policy
gaps through the repository owner.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| HSN-REQ-002, GR-001: approved isolation | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py) and [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [Rule](../../../infra/policy-as-code/opa/vnet/GR_001.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_001_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json); assignment unverified, default Audit. | Partial: subnet NSG association (except reserved subnets) and default outbound access off. No NSG rules, routes, peering, flows or reachability. Checkov and OPA do not match `azurerm_subnet`, inline `subnet` blocks on `azurerm_virtual_network`, `azapi_resource_action`, or other templates or tools. Manual end-to-end flow tests required; policy and network owners. |
| HSN-REQ-003, GR-002: encrypted paths | No VNet transport check identified. | No VNet transport policy/test identified. | Definition and assignment for actual paths unverified. | VNet alone does not configure TLS; security and policy owners verify dependent services. |
| HSN-REQ-003, GR-003: tag metadata | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [Rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment unverified, default Audit. | Partial VNet-only non-empty checks; whitespace, approved values and attribution gaps; [notes](../../../infra/policy-as-code/VNet.md). The Azure run checked the plan. Policy assignment remains unverified. |

Files do not prove equivalent coverage, successful tests, Azure assignment or
enforcement. Other resources and live effects require separate validation.

## Verify that it works

Run these only in an environment you are authorised to test. Use test virtual
machines in the spokes. Open new connections after a rule change.

| Check | How | Expected result |
| --- | --- | --- |
| Peering state | List the peerings on the hub and each spoke. | Both directions show `Connected`. |
| Effective routes | `az network nic show-effective-route-table --resource-group <resource-group> --name <nic-name> --output table` on source and destination. | Forward and return next hops match the design. |
| Allowed connection | [Connection troubleshoot](https://learn.microsoft.com/azure/network-watcher/connection-troubleshoot-manage) from a test client to an approved destination and port. | Reachable, over the designed path. |
| Denied connection | Use a known listening service from a prohibited source, including hub to spoke. | Match the refusal to the intended rule. A timeout alone is inconclusive. |
| Bypass attempt | Try a direct path that should go through inspection, such as spoke to spoke or direct internet. | No direct connection succeeds. Correlate each permitted test with its inspection log and both route tables. |
| Name resolution | Resolve each required name from a test client. | The designed address. |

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

## Promotion gates and acceptance

These are example gates, not an agreed status model. The repository owner is to
agree decision rights and evidence.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, traceability, contract and risks ready for review? | Network/architecture owners; review unverified. |
| Architecture approval | Threat model, ADR, security, operations and exceptions accepted? | Architecture, security, engineering and operations; all approvals missing. |
| Deployable | Components, controls, tests, versions and runbooks verified? | Engineering, security and operations; evidence missing. |

Architecture approval, general deployability and environment-specific
deployment authorisation are separate. No live deployment is required merely
to approve architecture. Environment connectivity needs separately authorised
verification.

## Validation checklist

- [ ] Confirm requirements, measurable criteria, sources and decision owners.
- [ ] Agree contract, enterprise dependencies and all WAF (Well-Architected Framework) trade-offs.
- [ ] Review threat model, flow matrix, controls and residual risk.
- [ ] Test the pattern, implementation and controls at a recorded revision.
- [ ] Agree operations, migration, rollback, recovery and offboarding.
- [ ] Obtain separate gate reviews and, if authorised, [test permitted and denied paths](#verify-that-it-works) in Azure.

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| HSN-OPEN-001 | HSN-REQ-001–005, HSN-DEC-001 | Ownership, contract, flow requirements and targets not agreed. | Network and repository owners | Review with consumers; dated agreement TBD. | Open |
| HSN-OPEN-002 | HSN-DEC-001–002 | ADR Recommended, not Accepted; VNet component tested at commit `b7f4148`, end-to-end traffic revision still open. | Architecture and engineering owners | Review the ADR and record an end-to-end tested revision; approval TBD. | Open |
| HSN-OPEN-003 | HSN-REQ-002–003, GR-001–003 | Partial controls; no live assignment or integrated flow evidence. | Policy and security owners | Test lifecycle and approved/denied flows after authorisation; evidence TBD. | Open |
| HSN-OPEN-004 | HSN-REQ-004–005 | Recovery, monitoring, capacity and cost ownership unverified. | Operations and FinOps owners | Set targets and exercise restoration; evidence TBD. | Open |
| HSN-OPEN-005 | HSN-SRC-004 | Regional limits and environment behaviour remain unverified. | Evidence verifier/network owner | Check sources, regional limits and behaviour before use; date TBD. | Open |
| HSN-OPEN-006 | HSN-REQ-001–005 | The foundation model exists. Integrated consumer and current harness evidence remain incomplete. | Repository owner | Confirm the source of truth. | Open |

## Related artefacts and sources

- [Workload design](hub-spoke-landing-zone.md) and
  [private connectivity platform](private-service-connectivity-platform.md).
- [Hybrid connectivity](hybrid-connectivity-platform.md),
  [network security inspection](network-security-inspection-platform.md),
  [NAT Gateway](nat-gateway-platform.md) and
  [Virtual WAN](virtual-wan-platform.md) platform designs.
- [VNet runbook](../../runbooks/virtual-network.md),
  [sample workload design](../../workload-designs/virtual-network-sample.md) and
  [resource standard](../../standards/virtual-network.md).
- [VNet pattern](../../patterns/networking/virtual-network.md) and
  [resource standard](../../standards/virtual-network.md).
- The [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
  covers ingress options, not a hub selection decision. No networking service guide identified.
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md),
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md),
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- Microsoft Learn: [hub-spoke topology](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke).
  Checked 2026-12-12 for peering and topology. Confirm regional limits separately.
