---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Network security and inspection platform

## Start here

This is guidance for a shared platform that filters and inspects network traffic
in Azure. It is not deployable. The virtual network module can attach an
existing route table. It creates neither the routes nor a firewall.
The [inspection pattern](../../patterns/networking/firewall-standard.md)
links separate NSG, route, firewall policy and firewall examples.
The landing zone includes an optional inspection path. The plan policy blocks forwarding.

Use it if your traffic crosses a trust boundary and an approved flow needs a
network control or inspection. It is not for application authorisation, ingress
product selection or endpoint security. See
[applicability](#applicability-and-boundaries).

Two controls are covered:

- A [network security group (NSG)](#network-security-groups) filters traffic at
  a subnet or network interface. It does not inspect payloads.
- A [firewall](#route-traffic-through-inspection), such as Azure Firewall,
  only inspects traffic that reaches it, normally because a route sends it there.
  For outbound HTTP and HTTPS on Standard or Premium, an
  [explicit proxy](https://learn.microsoft.com/azure/firewall/explicit-proxy)
  setting on the client can send it instead. It needs an application rule. Use
  it only as a fallback when you cannot change route tables, because a client
  might not be configured correctly
  ([Azure Firewall guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)).
  One Microsoft page still
  [labels it preview](https://learn.microsoft.com/azure/firewall/secure-firewall#network-security).
  Traffic that never reaches the firewall is not inspected.

Decide:

1. Which flows need inspection, and which go direct (NSI-DEC-002).
2. Whether to share a firewall, and which SKU (product tier) (NSI-DEC-001).
3. Whether any traffic is decrypted for inspection (NSI-DEC-003).
4. How you monitor, recover, size and pay for it (NSI-DEC-004).

Do this in order:

1. List every flow: source, destination, protocol, direction, sensitivity,
   volume and whether it needs inspection. Done when each owner agrees their
   rows.
2. Mark each flow as inspected, direct or denied. A direct flow that needs an
   exception names an approver and an expiry. Done when no flow is unmarked.
3. Choose the control and SKU from the [decision inputs](#decision-inputs).
   Done when the choice and its limits are recorded.
4. [Define routes](#route-traffic-through-inspection) in both directions,
   including private endpoints and outbound access. Done when the effective
   routes on each source and return subnet show the intended next hop.
5. Write allow rules from the flow list, then deny the rest. Done when each rule
   traces to a flow.
6. Test permitted, denied, bypass and return paths. Done when the results match
   the flow list and the logs show the inspected flows.

You need a network owner, a security owner, an operations team and consumer
owners. None is appointed here.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.1 |
| Domain | Networking, with security, management and governance dependencies |
| Owner | Network security platform owner recommended. Appointment unverified. |
| Last reviewed | 2026-12-08, authoring repository review |

## Business need and platform outcome

The [programme](../../../COVERAGE.md) calls for a reusable network security and
inspection capability. This design recommends an interface for controlled network
paths, policy and operational evidence across platform and consumer trust
boundaries. It is not a workload security design.

The business sponsor, actual estate, requirements and accepted enterprise targets
are unverified. No live environment, deployment or testing is documented here.

## Applicability and boundaries

Use this design for traffic crossing boundaries where approved flows require
network controls or inspection. A local rule or direct path may be appropriate
where central inspection is not required and the owner agrees.

This design does not:

- select an ingress product
- design application-layer authorisation
- replace endpoint security
- promise inspection of encrypted payloads.

Application, identity and data protection remain with their owners. Adjoining
designs are [hub-and-spoke](hub-spoke-platform.md) (a central hub network with
workload networks, called spokes, connected to it),
[private service connectivity and DNS](private-service-connectivity-platform.md)
and [hybrid connectivity](hybrid-connectivity-platform.md).

The design assumes:

- a network owner can supply a flow inventory, effective routes and return paths
- security can define inspection scope
- an operations team can manage policy and alerts.

Missing flows, incompatible routing, missing SKU features or unassigned ownership
block design acceptance. No real addresses are used.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended flow onboarding, policy request, inspection-path and incident interfaces. Eligibility and versions TBD. | Network/security and consumer owners. Agreement unverified. |
| Variants and prerequisites | Central or distributed controls, and direct paths where justified. Requires an approved flow matrix, route design and feature compatibility. | Network/security owners. Supported variants unverified. |
| Service expectations | Availability, throughput, latency, logging, support hours and recovery targets TBD. No service level objective (SLO) agreed. | Platform and consumer owners unconfirmed. |
| Ownership and boundaries | Platform would operate shared policy and inspection. Consumer owns workload controls and service authorisation. Security owns risk review. | Responsibility split and escalation unverified. |

## Platform architecture

### Topology and flows

This example follows one approved flow between spokes through a stateful hub firewall.

![A routed request from spoke A reaches spoke B through a hub firewall. The reply traverses the same firewall in reverse.](../../diagrams/network-inspection-path.drawio.svg)

Check both route tables against the flow matrix. Test an allowed connection and a prohibited connection, then compare the results with firewall logs. Hybrid and internet paths need their own checks.

[Edit the logical view in draw.io](../../diagrams/network-inspection-path.drawio). Design example, 12 December 2026.

Consumers submit the source, destination, protocol, direction, sensitivity,
expected volume and required inspection for each flow. Network and security
owners design both directions, including route selection, rule order, alternate
paths and failure behaviour.

For inbound, outbound, spoke-to-spoke, hybrid and private-service paths,
establish separately whether inspection is required and actually traversed. A
firewall's presence does not establish coverage. Operators manage policy through
scoped control-plane (Azure management) access. Telemetry follows its own
protected path. The existing Azure baseline is unknown, and the target is only a
recommendation.

### Route traffic through inspection

In a hub-and-spoke network, a user-defined route (UDR) sends traffic to the
firewall. A UDR is a route you add to a route table on a subnet. Its next hop is
the firewall's private IP address, with type virtual appliance. Microsoft
recommends UDRs for spoke-to-spoke, spoke-to-internet and spoke-to-hybrid traffic
([Azure Firewall guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)).
Virtual WAN hubs use routing intent instead (same source). This design does not
cover Virtual WAN further.

Check these when you write routes:

- Azure picks the route with the longest (most specific) matching prefix
  ([routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview)).
  A `0.0.0.0/0` route alone does not capture destinations that have a more
  specific route, such as peered networks.
- Design the return path too. A stateful firewall needs both directions of a
  connection. Asymmetric routing means the two directions take different paths.
- Do not put a `0.0.0.0/0` route on a VPN `GatewaySubnet`. It can prevent the
  gateway from functioning properly. Do not disable route propagation there. If
  you do, the gateway does not function
  ([routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview)).
- Microsoft advises against Azure Firewall for traffic control inside one
  virtual network. Use NSGs there
  ([Azure Firewall guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)).

[VNET-STD-006](../../standards/virtual-network.md) calls for a firewall or
appliance on the spoke egress path unless the design records another approved
path. For [central NAT](nat-gateway-platform.md#topology-routing-and-precedence),
keep the spoke route to the firewall. Associate the NAT gateway with
`AzureFirewallSubnet` for outbound address translation.

Check the [Azure Firewall rule order](https://learn.microsoft.com/en-us/azure/firewall/rule-processing)
as well as the route. A matching network rule stops application rule processing,
even when the application rule collection has a lower priority number.
For example, a broad network allow on TCP 443 can defeat a domain restriction.
Use fresh connections to test an allowed name and a prohibited name. Check
which rule handled each request. A timeout alone cannot prove a policy denial.

**Check the firewall management path before changing a default route.**
For [forced tunnelling](https://learn.microsoft.com/en-us/azure/firewall/forced-tunneling)
to an on-premises appliance, enable the
[management network interface](https://learn.microsoft.com/en-us/azure/firewall/management-nic).
Basic already enables it. For a virtual network deployment with this interface,
reserve `AzureFirewallManagementSubnet` of `/26` or larger and a management
public IP. Keep the management subnet's default route to the internet and
gateway route propagation off. Do not copy the data subnet's routes to it.

Enabling the interface on an existing firewall requires a stop and restart.
Schedule downtime and recheck the firewall's private IP and every route that
uses it. The IP can change. Forced tunnelling rules out inbound internet
access through destination network address translation. Enabling the
management interface alone does not impose that restriction.

### Private endpoints bypass NSGs and default routes

A private endpoint is a private IP address in your network for an Azure service.
By default, the endpoint subnet has network policies disabled for its private
endpoints. This does not disable filtering on the client subnet.

1. Enable private endpoint network policies on the subnet that hosts the
   endpoint, for NSGs, route tables or both. The setting affects all private
   endpoints in that subnet
   ([network policies](https://learn.microsoft.com/azure/private-link/disable-private-endpoint-network-policy)).
2. To inspect the traffic, add a route on the source subnet that overrides the
   endpoint's `/32` route. Its prefix must be no broader than the address space
   of the endpoint's virtual network. A `0.0.0.0/0` route does not override it
   ([network policies](https://learn.microsoft.com/azure/private-link/disable-private-endpoint-network-policy)).
3. Keep the flow symmetric. Microsoft recommends Azure Firewall application
   rules, because the firewall then always applies source network address
   translation (SNAT). With network rules or another virtual appliance, you must
   configure SNAT
   ([inspect private endpoint traffic](https://learn.microsoft.com/azure/private-link/inspect-traffic-with-azure-firewall)).
4. Resolve the service name from each client network. Match the address to
   the intended private endpoint. Check the effective route and correlate a
   successful service request with the expected firewall rule.
5. Repeat from a source the firewall should deny. Confirm a matching deny
   log. A DNS error or service authorisation failure leaves inspection unproven.

Application rules filter by name for HTTP, HTTPS and MSSQL only. SQL name
filtering in application rules needs SQL proxy mode (port 1433). For redirect
mode, filter by name in network rules. These then need SNAT (step 3) and Azure
Firewall DNS proxy enabled
([Azure Firewall guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)).
Basic does
not have name filtering in network rules (see [decision inputs](#decision-inputs))
([choose a SKU](https://learn.microsoft.com/azure/firewall/choose-firewall-sku)).
A route table holds 400 routes
by default, so one route per endpoint may not scale. See the
[Private Link pattern's traffic control](../../patterns/networking/privatelink-standard.md#traffic-control),
which is guidance only.

### Outbound access

An NSG rule that allows outbound internet traffic does not provide connectivity.
Name an explicit outbound method for each subnet that needs it, such as:

- a NAT gateway
- a firewall or appliance reached by a UDR
- outbound rules on a Standard load balancer
- a public IP address on a network interface.

With API versions released after 31 March 2026, subnets in new virtual networks
are private by default and need an explicit method. Existing virtual networks and
earlier API versions keep the old behaviour
([default outbound access](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access)).

Warnings from the same source:

- In a private subnet, routes with next hop `Internet` that bypass a firewall
  fail unless the source also has an explicit outbound method.
- Existing virtual machines must be stopped and deallocated before a change to
  the subnet's private setting takes effect.
- Private subnets do not apply to delegated or managed subnets that host
  platform services.

The repository's virtual network module turns default outbound access off
(`VNET-STD-003`).

### Components, standards and interfaces

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Inspection service | Candidate stateful filtering. NSI-REQ-001–002, 004–005. | Azure Firewall is a candidate with Basic, Standard and Premium SKUs (NSI-SRC-004, 009). Actual feature, region and capacity selection unverified. | Network/security owners. No deployment. |
| Routes and segment rules | Route approved flows through required controls. NSI-REQ-001–002. | Flow matrix, effective forward and return routes, rule and exception ownership. | Network/consumer owners. No path evidence. |
| Encryption and identity | Protect paths, management and retained data. NSI-REQ-003. | GR-002. TLS inspection, if recommended, needs separate security, privacy, certificate and compatibility decisions. | Security/identity/consumer owners. Settings unverified. |
| Telemetry and tags | Detect changes, support incidents and attribution. NSI-REQ-004–005. | Protected logging, retention, alert routing and GR-003 values. See [logging and alerts](#logging-and-alerts). | Operations/governance owners. Integration unverified. |

### Decision inputs

The product facts below come from Microsoft Learn. Values for your estate are
yours to supply.

| Input | What Microsoft states | What you decide or still need |
| --- | --- | --- |
| SKU ([choose a SKU](https://learn.microsoft.com/azure/firewall/choose-firewall-sku)) | Basic: up to 250 Mbps, threat intelligence alerts only, no network-rule FQDN (domain name) filtering, DNS proxy or web categories. Standard: up to 30 Gbps, adds those. Premium: up to 100 Gbps, adds TLS inspection and intrusion detection and prevention (IDPS). | Lowest SKU that meets your security and throughput needs. Check [features by SKU](https://learn.microsoft.com/azure/firewall/features-by-sku) and region availability. |
| Single connection size | Largest single flow: 1 Gbps on Standard, 10 Gbps on Premium. Not stated for Basic ([choose a SKU](https://learn.microsoft.com/azure/firewall/choose-firewall-sku)). | Compare with your largest flow. |
| Subnet | A dedicated subnet named `AzureFirewallSubnet`, `/26` or larger ([guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)). | Reserve the address space. |
| SNAT ports | 2,496 ports per public IP per firewall instance. Two instances by default, up to 20. Microsoft advises at least five public IPs where port exhaustion is a risk (same source). | Expected outbound connections and number of public IPs. |
| Zones ([reliability](https://learn.microsoft.com/azure/reliability/reliability-firewall)) | Zone-redundant by default in regions with multiple availability zones. A zonal firewall alone does not survive loss of its zone. | For new deployments, [leave zones unspecified](https://learn.microsoft.com/azure/firewall/features-by-sku). Check regional support and record the evidence for existing deployments. A blank zone list alone proves neither configuration. |
| Region loss (same source) | The firewall is a single-region service. Another region needs its own firewall, routing and failover logic that you build. | Recovery target and design. This design has none. |
| Scaling (same source) | Scaling out takes five to seven minutes. | Whether bursts need [prescaling](https://learn.microsoft.com/azure/firewall/prescaling). |
| Default route from on-premises | If `AzureFirewallSubnet` learns one by BGP (a routing protocol), check the egress design before accepting that route ([guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)). | For forced tunnelling, check the [management path](#route-traffic-through-inspection) and inbound requirements. |
| Firewall unavailable | Not verified here. Do not assume routed traffic fails open (bypasses the firewall) or fails closed (is dropped). | Network owner tests it and records the result. |

### Logging and alerts

Collect at least these. This list is a recommendation, and retention is yours to
set.

- Firewall resource logs. Azure does not store them until you create a diagnostic
  setting
  ([monitor Azure Firewall](https://learn.microsoft.com/azure/firewall/monitor-firewall)).
  Select the rule, threat intelligence and, where used, IDPS and DNS proxy
  categories. Microsoft advises the structured log format
  ([guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)).
- The activity log, with alerts on firewall rule, policy, route and NSG changes.
- Virtual network flow logs (`VNET-STD-004` in the
  [virtual network standard](../../standards/virtual-network.md)).
- Metric alerts on throughput, firewall health state, SNAT port utilisation and
  the latency probe, plus Resource Health alerts
  ([guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)).

Alert thresholds and recipients are unverified.

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement, region, quotas and protected state. | Enterprise supplies scope. Platform manages shared controls. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates networks and peerings. The inspection option creates and associates two route tables and two network security groups. |
| Identity | Management and emergency access. | Identity team supplies scoped roles. Platform reviews. Consumer owns workload identity. | Assignments and access tests missing. |
| Networking | Route, DNS, hybrid, egress and private-service paths. | Network supplies path inventory. Consumers approve flows and validate clients. | Effective routes and bypass evidence missing. |
| Governance | GR-001–003, policy scopes and exceptions. | Governance/security review controls. Consumers document impact. | Coverage and assignment unverified. |
| Monitoring | Inspection logs, alerts, retention and incidents. | Operations supplies collection and escalation. Security and consumers triage. | Telemetry, privacy and support agreement missing. |

## Network security groups

A [network security group (NSG)](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
filters inbound and outbound traffic for Azure resources in virtual networks.
It is the distributed segment control to consider alongside, or instead of,
central inspection (NSI-DEC-002). Private endpoints need
[extra steps](#private-endpoints-bypass-nsgs-and-default-routes).

Microsoft's overview states:

- Rules have priorities from 100 to 4096. Lower numbers are processed first,
  and processing stops at the first match.
- NSGs are stateful. Rule changes affect new connections only.
- Default rules allow traffic between addresses in the `VirtualNetwork` service
  tag, inbound from the Azure load balancer and outbound to the internet. They
  deny the rest. You cannot remove them, but higher-priority rules can override
  them.
- Service tags (Microsoft-managed address groups) and application security groups
  (named groups of virtual machines) reduce explicit address lists.
- Azure Virtual Network Manager security admin rules are evaluated before NSG
  rules. An "Always allow" admin rule sends traffic straight to the resource,
  bypassing conflicting NSG rules, including denies. Include admin rules in
  every flow review.
- NSG flow logs retire on 30 September 2027. New NSG flow logs can no longer be
  created, and after retirement Azure deletes existing NSG flow log resources.
  Use virtual network flow logs
  (see [Network Watcher](../management/network-watcher-platform.md)).

The `VirtualNetwork` tag is much wider than one virtual network. It covers the
network's address space, peered networks, networks connected to a virtual network
gateway and connected on-premises address spaces. It also covers the host's
virtual IP address and address prefixes used on UDRs. It might contain default
routes
([service tags](https://learn.microsoft.com/azure/virtual-network/service-tags-overview)).
So the defaults do not separate spokes from each other or from on-premises.

Recommended:

1. Add allow rules from the approved flow matrix.
2. Add deny rules at a higher priority than the defaults for everything else,
   including `VirtualNetwork` and internet traffic. The default allows stay in
   force until you do. Keep the platform traffic a service needs.
3. Before applying an NSG to a service subnet, check the port requirements in
   that service's documentation. A service stops working properly if you deny a
   port it needs. Start from the
   [list of services deployed into virtual networks](https://learn.microsoft.com/azure/virtual-network/virtual-network-for-azure-services).
4. Name an owner for each NSG and exception.

An NSG is not payload inspection. Effective rules and enforcement here are
unverified.

## Technical design and decisions

All decisions are recommended, with accountable decision-makers unconfirmed.
Review consequential placement, inspection and failure-mode choices for a future
architecture decision record (ADR).
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended, not an accepted inspection decision.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| NSI-DEC-001 | NSI-REQ-001, 004–005 | Consider a shared stateful firewall where required paths can be routed through it. Central policy reduces duplication but concentrates failure and capacity. | Recommended. NSI-SRC-004. Selection and coverage unverified. | Network/security. |
| NSI-DEC-002 | NSI-REQ-001–002 | Classify every flow and explicitly design routing, rules, return and bypass handling. | Recommended. GR-001. Actual paths unverified. | Network/security. |
| NSI-DEC-003 | NSI-REQ-003 | Require approved transport and separately decide whether any decryption is justified. Encryption protects content but may limit payload inspection. | Recommended. GR-002. Feature and privacy evidence missing. | Security/privacy/consumer. |
| NSI-DEC-004 | NSI-REQ-004–005 | Establish monitoring, failure behaviour, capacity and shared-cost allocation before service adoption. | Recommended. Targets and evidence missing. | Operations/network/FinOps. |

Exceptions need scope, risk, compensating controls, accountable approver, review
or expiry and evidence. None is approved here.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Shared stateful firewall | NSI-REQ-001–002, 004–005. NSI-DEC-001–002. | Shared inspection is required and supported routes exist. | Central policy and telemetry, with shared failure, latency and route complexity. Azure Firewall is only a candidate. |
| Distributed segment controls | NSI-REQ-001–002. NSI-DEC-002. | Local isolation or ownership better fits the flow. | Less central dependency but more policy coordination and drift risk. |
| Direct path with exception | NSI-REQ-002. NSI-DEC-002. | Central inspection not required, or a justified exception is approved. | Reduced inspection visibility. Retain required controls and approval. |
| Decryption for selected flows | NSI-REQ-003. NSI-DEC-003. | Security and privacy owners approve a supported, necessary use. | Certificate lifecycle, confidentiality and compatibility impact. Azure Firewall TLS inspection needs Premium. Support for your flows is unverified. |

## Security and threat model

Assets include traffic, rule and route configuration, credentials and logs.
Boundaries include external or hybrid to hub, hub to spoke, spoke to spoke,
private-service, management and telemetry flows. No formal threat model or risk
acceptance was identified. The security owner is to lead one.

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| NSI-THR-001: bypass or asymmetric route evades inspection | NSI-REQ-001–002. [GR-001](../../standards/all-resources/GR-001-network-isolation.md). | Network/security map forward, return and alternative paths and validate effective rules. They check [private endpoints](#private-endpoints-bypass-nsgs-and-default-routes), which skip NSGs by default and are not captured by a `0.0.0.0/0` route. | Allowed, denied and bypass tests missing. | Unseen paths remain possible. Owner and acceptance unverified. |
| NSI-THR-002: excessive rule or privileged change enables lateral access | NSI-REQ-002–003. GR-001, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md). | Security/identity review least-privilege access, rule changes and logging. | Negative rule, access and drift tests missing. | Compromise and unlogged change risk. Acceptance unverified. |
| NSI-THR-003: inspection outage or saturation disrupts consumers | NSI-REQ-004–005. | Operations/network assess dependencies, failure behaviour, capacity and recovery. | Load and restoration exercises missing. | Fail-open or fail-closed behaviour not assumed. Risk owner and acceptance unverified. |
| NSI-THR-004: sensitive payload or logs exposed | NSI-REQ-003–004. GR-002. | Security/privacy owners review decryption, log minimisation, access and retention. | Transport, access and retention tests missing. | Privacy and visibility trade-off. Acceptance unverified. |

## Pattern selection

The [inspection pattern](../../patterns/networking/firewall-standard.md)
applies the [network security standard](../../standards/network-security-inspection.md)
to traffic between spokes. The current hub controls reject forwarded traffic.
The network and policy owners must resolve this before implementation.

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| NSI-REQ-001–002 | [VNet pattern](../../patterns/networking/virtual-network.md), buildable. [VNet standard](../../standards/virtual-network.md). | One VNet and its listed subnets only. Creates no rules, routes or inspection. | Address capacity, supplied security groups and external controls. |
| NSI-REQ-001–002 | [Private Link pattern](../../patterns/networking/privatelink-standard.md), guidance. | The [Key Vault](../../../infra/terraform/modules/security/key-vault/main.tf) and [Event Hubs](../../../infra/terraform/modules/integration/event-hubs/main.tf) modules configure service-specific endpoints. | Neither module establishes an inspected path. Verify DNS, endpoint subnet policies, routes and return traffic. |
| NSI-REQ-001–005 | [Firewall and routing guidance](../../patterns/networking/firewall-standard.md). No deployable inspection root. | Platform owns path and operating integration. | Engineering/security owners define component, variants, tests and lifecycle. |

## Well-Architected Framework and evidence

This is a platform design lens, not certification. The cited Microsoft pages
support the product statements above. The choices below are local
recommendations. Microsoft's
[Azure Firewall guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall)
covers all five pillars.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | NSI-REQ-004, NSI-DEC-004. | Shared failure domain. Failover and recovery are untested. | NSI-SRC-010, 011. |
| Security | NSI-REQ-002–003, NSI-DEC-002–003. GR-001/002. | Inspect required paths without assuming decryption or universal coverage. | NSI-SRC-010. |
| Cost Optimization | NSI-REQ-005, NSI-DEC-004. GR-003. | See the cost drivers below. Measure and allocate them. | NSI-SRC-009, 010. Prices not checked. |
| Operational Excellence | NSI-REQ-004, NSI-DEC-004. | Rule review, alert triage and ownership require sustained operation. | NSI-SRC-010, 012. The candidate operating runbook exists and is untested. |
| Performance Efficiency | NSI-REQ-005, NSI-DEC-001. | Inspection may add latency and bottlenecks. IDPS in alert and deny mode can affect both. Benchmark actual flows. | NSI-SRC-009, 010. Region support unverified. |

Cost drivers:

| Driver | Charged by | Source |
| --- | --- | --- |
| Firewall deployment, one or more per region | Fixed, per firewall per hour. Rate depends on SKU and region. | [Choose a SKU](https://learn.microsoft.com/azure/firewall/choose-firewall-sku) |
| Data processed by the firewall | Usage, per GB | Same |
| Firewall policy shared by more than one firewall | Fixed rate. Free with zero or one firewall. | [Guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall) |
| Firewall log processing and storage | Usage. Top flow and flow trace logs are expensive. | Same |
| Virtual network flow logs | Usage, per GB collected, with 5 GB a month free per subscription. Storage is charged separately, as is traffic analytics if enabled. | [Flow logs](https://learn.microsoft.com/azure/network-watcher/vnet-flow-logs-overview) |
| Public IP addresses | Remove unused ones after checking SNAT use. | [Guidance](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall) |
| Peering from a client network to a hub firewall, on private endpoint paths | Usage | [Private endpoint inspection](https://learn.microsoft.com/azure/private-link/inspect-traffic-with-azure-firewall) |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review flow, route, policy, telemetry and capacity requests. | Consumer supplies approved needs and representative test points. Security assesses risk. | Candidate operating runbook exists. Contract and onboarding rehearsal remain open. |
| Operations | Monitor path health, rules, [alerts](#logging-and-alerts) and capacity. Coordinate incidents and recovery. | Consumers report impact. Security triages and approves policy. | Alerts, support hours and recovery exercises missing. |
| Change and transition | Assess affected flows, policy versions, interfaces and dependencies. Stage changes and set rollback triggers. | Consumers test permitted and denied paths. Security reviews. | Compatibility, migration and rollback feasibility unverified. Stop and escalate if unsafe. |
| Exceptions and deprecation | Track approval, expiry, notice and dependency inventory. | Risk owner accepts exceptions. Consumers migrate. | Approval, notice and support period missing. |
| Offboarding | Remove authorised rules, routes and access. Handle logs and state under retention rules. | Consumer confirms dependencies removed. Security reviews retained evidence. | Disposal and handover evidence missing. |

## Deployment and guardrails

| Requirement ID | Pattern and component | Deployment root | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| NSI-REQ-001, 005 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md), network dependency only. | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md). | Existing resource group, approved address allocation and tags. Terraform 1.9 to below 2.0, AzAPI ~> 2.12 and AzureRM 4.11 to below 5.0 per root. | [Azure test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) detected and fixed default outbound access drift. It did not test inspection. |
| NSI-REQ-001–005 | [Four isolated examples](../../patterns/networking/firewall-standard.md#review-the-four-components-separately) cover filtering, routing, policy and firewall configuration. Integration and telemetry remain open. | [Landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) can bind two subnet pairs of security groups and routes to the firewall path. | Approved scope, flow matrix and protected backend. State owner, locking, backup and recovery TBD. | [Azure test](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md) built one hub, two spokes and four peerings. It did not test inspection. |

The [module inputs](../../../infra/terraform/modules/networking/virtual-network/variables.tf)
accept `route_table_id`, `nat_gateway_id` and `network_security_group_id`
per subnet, subject to the reserved subnet rules. They expose no switch for
private endpoint network policies. Verify the deployed setting before relying
on an inspection route.

The single-service root attaches one NSG with only Azure's default rules to each
subnet that can take one. It cannot attach a route table or NAT gateway, so its
subnets get no outbound internet path from the root.

The landing-zone root defaults [forwarded traffic](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-manage-peering)
(`peering_allow_forwarded_traffic`) to `false` in both directions. The global switch affects every spoke. The inspection option requires the switch off and sets forwarding for its selected pair. The root can attach an existing route table with
`route_table_id`, but it does not expose `nat_gateway_id`.

The [forwarding rule](../../../infra/policy-as-code/opa/vnet/HUB_STD_007.rego)
rejects plans that enable forwarding. The inspected example above needs
forwarding on the receiving peerings. Stop until the design, policy and
per-spoke configuration agree. A successful peering test alone cannot
demonstrate inspection.

Cross-domain composition belongs only in the reference landing zone. Modules
remain flat without sibling calls. Avoid local-state fallback or duplicate
resource ownership. Coordinate implementation with the repository owner.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| NSI-REQ-002, GR-001: controlled paths | [VNet subnet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py). No inspection-path check. | [Rule](../../../infra/policy-as-code/opa/vnet/GR_001.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_001_test.rego). No inspection-path rule. | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json), default effect Audit. Assignment unverified. | Partial: NSG association (reserved subnets exempt) and default outbound access off only. See [limits](../../../infra/policy-as-code/VNet.md). Manual end-to-end path verification needed. Network/policy owners. |
| NSI-REQ-003, GR-002: encryption | No inspection-path transport check identified. | No inspection-path transport rule/test identified. | Applicable definition and assignment unverified. | Verify actual endpoints and retained data. Security/policy owners. |
| NSI-REQ-005, GR-003: tags | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py), [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [Rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json). Assignment unverified. | VNet-only partial checks ([notes](../../../infra/policy-as-code/VNet.md)). Inspection-resource coverage missing. Policy/governance owners. |

Passing the GR-001 checks does not mean flows are restricted. An NSG with only
default rules passes them. File existence is not proof of equivalent coverage,
successful end-to-end inspection, Azure assignment or enforcement.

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

## Current candidate delivery scope

The current [pattern](../../patterns/networking/firewall-standard.md), [module](../../../infra/terraform/modules/networking/azure-firewall/README.md), [example](../../../infra/terraform/examples/azure-firewall/README.md) and [runbook](../../runbooks/network-security-inspection-operations.md) are scoped candidates. Optional inspection composes firewall policy, firewall, routes and security groups. HUB-STD-007 still rejects required forwarding, so this candidate is blocked. No live inspection or return path is proved.

Follow the pattern requirement dispositions and numbered runbook checks. Keep unperformed client, denial, telemetry, performance and recovery checks open.

## Promotion gates and acceptance

Gates and decision rights are recommended, subject to repository owner agreement.
Independent reviews are separate. No acceptance is recorded.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, source, requirements, contract and open risks ready for review? | Network security architect and repository owner. Unverified. |
| Architecture approval | Threat model, alternatives, exceptions and ownership reviewed independently? | Architecture, security, engineering and operations reviewers. Each acceptance missing. |
| Deployable | Component, root, tests, lifecycle controls and runbooks evidenced at a named revision? | Engineering, security and operations reviewers. Each acceptance missing. |
| Environment verification | Separately authorised checks of effective routes, bypass, inspection and operations in the intended environment. | Environment owner and operators. Authorisation and evidence missing. Not a prerequisite for general architecture approval. |

## Validation checklist

- [ ] Confirm requirements, owners, service contract, targets and source of truth.
- [ ] Review all paths, encryption, threat model, exceptions and five pillars.
- [ ] Verify implementation, controls, versioned tests and operational lifecycle.
- [ ] Obtain separate reviewer decisions and any environment authorisation.

## Requirements and traceability

These respond to programme and repository controls. They are not accepted
enterprise requirements. Acceptance criteria and the canonical shared
machine-readable traceability model are unverified. The repository owner is to
confirm them.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| NSI-SRC-001 | [Programme](../../../COVERAGE.md), network security and inspection topic | Repository, 2026-12-08. Detailed requirements unverified. |
| NSI-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability above. |
| NSI-SRC-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) | ADR Recommended, 2026-12-07. No inspection product selected. |
| NSI-SRC-004 | [Azure Firewall overview](https://learn.microsoft.com/en-us/azure/firewall/overview) | Opened and checked 2026-12-08 for stateful firewall and SKUs. |
| NSI-SRC-005 | [NSG overview](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview) | Opened and checked 2026-12-08. |
| NSI-SRC-006 | [Private endpoint network policies](https://learn.microsoft.com/azure/private-link/disable-private-endpoint-network-policy) and [inspection with Azure Firewall](https://learn.microsoft.com/azure/private-link/inspect-traffic-with-azure-firewall) | Opened and checked 2026-12-08. |
| NSI-SRC-007 | [Service tags](https://learn.microsoft.com/azure/virtual-network/service-tags-overview) and [traffic routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview) | Opened and checked 2026-12-08. |
| NSI-SRC-008 | [Default outbound access](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access) | Opened and checked 2026-12-08. |
| NSI-SRC-009 | [Choose an Azure Firewall SKU](https://learn.microsoft.com/azure/firewall/choose-firewall-sku) | Opened and checked 2026-12-08. |
| NSI-SRC-010 | [Well-Architected guide for Azure Firewall](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall) | Opened and checked 2026-12-08. |
| NSI-SRC-011 | [Reliability in Azure Firewall](https://learn.microsoft.com/azure/reliability/reliability-firewall) | Opened and checked 2026-12-08. |
| NSI-SRC-012 | [Monitor Azure Firewall](https://learn.microsoft.com/azure/firewall/monitor-firewall) | Opened and checked 2026-12-08. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| NSI-REQ-001 | Provide an inspection and policy interface for agreed paths (NSI-SRC-001, 003). | Eligibility, inspection scope and contract TBD. | NSI-DEC-001. [VNet pattern](../../patterns/networking/virtual-network.md) is a dependency only. | Network/security: validate path inventory and inspection visibility. Missing. |
| NSI-REQ-002 | Limit ingress, egress and inter-segment flows (NSI-SRC-002). | GR-001 approved flows and exceptions. Actual matrix TBD. | NSI-DEC-002. Routing and rules. | Network/security: test permitted, denied, bypass and return paths. Missing. |
| NSI-REQ-003 | Protect transport, management and retained data (NSI-SRC-002). | GR-002 approved transport and data protection. TLS baseline and exceptions TBD. | NSI-DEC-003. Endpoint and identity dependencies. | Security/consumer: test endpoints, access and telemetry protection. Missing. |
| NSI-REQ-004 | Operate and recover inspection safely (NSI-SRC-001). | SLO, support, retention and recovery targets TBD. | NSI-DEC-004. Operating model. | Operations: failure, alert and restoration exercises missing. |
| NSI-REQ-005 | Manage capacity, cost and attribution (NSI-SRC-001–002). | Traffic, headroom and budget TBD. GR-003 tags where supported. | NSI-DEC-004. The inspection pattern identifies shared costs and evidence needs. | Network/FinOps: measure and reconcile allocation. Evidence missing. |

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and links | Owner and verification |
| --- | --- | --- | --- | --- |
| NSI-REQ-001–005, NSI-DEC-001–004 | Design 0.1 | This document, the programme and the guardrails above. Approval record unknown. | Requirements, decisions and lifecycle tables. | Network security owner to confirm. |
| ADR-0001 | 2026-12-07 | [ADR](../../standards/decisions/0001-hub-spoke-private-link-networking.md), Recommended. Does not select a firewall. | NSI-DEC-001–002. | Architecture owner. Acceptance missing. |
| VNet pattern and component | Pattern 0.1. Working revision unknown. | [Pattern](../../patterns/networking/virtual-network.md), buildable. [Module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [root](../../../infra/terraform/examples/virtual-network/README.md) exist. | NSI-REQ-001. No inspection integration. | Repository/engineering owners record tested revision. |
| GR-001–003 | Guardrail files. Revision unknown. | Intent is in NSI-SRC-002. [VNet control notes](../../../infra/policy-as-code/VNet.md) are partial and separate. | NSI-REQ-002–003, 005. | Policy owner to record applicable scope and evidence. |

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| NSI-OPEN-001 | NSI-REQ-001, 004–005 | Contract, inspection scope, targets and accountable owners unknown. | Network/security/repository owners | Agree requirements and decision rights. Dated agreement missing. | Open |
| NSI-OPEN-002 | NSI-DEC-001–003, GR-001–002 | Paths, product features for your flows, firewall failure behaviour, decryption, threat model and residual risk unverified. | Network/security/privacy owners | Review each path. Request `evidence-verifier` for uncertain product behaviour and retain assessment. | Open |
| NSI-OPEN-003 | NSI-REQ-001–005, GR-001–003 | The inspection pattern is guidance. The implementation, lifecycle controls and tests remain open. | Engineering/policy owners via repository owner | Define contracts and record versioned results and coverage. | Open |
| NSI-OPEN-004 | NSI-DEC-004 | Operations, recovery, cost allocation and independent reviews missing. | Operations/FinOps/architecture owners | Agree runbooks, evidence and promotion gates. | Open |

## Related artefacts and sources

- [Networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md),
  [networking patterns](../../patterns/networking/README.md),
  [network security and inspection standard](../../standards/network-security-inspection.md),
  [inspection pattern](../../patterns/networking/firewall-standard.md) and
  [ADR catalogue](../../standards/decisions/README.md).
- [Older workload design](hub-spoke-landing-zone.md) is not this platform
  design. Related platform designs are linked under boundaries.
- Microsoft Learn: NSI-SRC-004 to 012 above. The
  [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
  are linked for context. WAF here means Well-Architected Framework. No behaviour
  or limit has been tested in Azure.
