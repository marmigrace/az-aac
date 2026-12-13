---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Private service connectivity and DNS platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Not verified end to end. |
| Version | 0.1 |
| Domain | Networking, with security, governance and management dependencies |
| Owner | Network platform owner recommended. Appointment unverified. |
| Last reviewed | 2026-12-12. Checked endpoint routing, DNS forwarding, fallback and the Key Vault test. |

## Business need and platform outcome

This design is a shared way to reach Azure services over private addresses, with
names that resolve correctly. A private endpoint is a network interface with a
private IP address from your virtual network. It connects to a service powered
by Azure Private Link. DNS (Domain Name System) turns the service name into that
address.

Use this document if you run the platform network or DNS, or you need private
access to a service. The next document to use is the
[private service access pattern](../../patterns/networking/privatelink-standard.md).
The [DNS module](../../../infra/terraform/modules/networking/private-dns-zone/README.md)
covers a new zone and explicit links. The separate
[endpoint module](../../../infra/terraform/modules/networking/private-endpoint/README.md)
requests a registry connection and supplies a zone group. Approval, forwarding
and generic policy checks remain with the service and network owners.
Individual service deployments provide [partial evidence](#deployment-and-guardrails).

The [programme](../../../COVERAGE.md) requests reusable private service connectivity
and DNS. The recommended outcome is an agreed network path and name resolution
interface between eligible consumer networks and supported services. It is not a
workload application or data design. It is not evidence that any consumer can
connect. Business sponsor and measurable outcomes are unverified.

### Start here

Before you change anything, read the pattern's
[changes that can break connectivity](../../patterns/networking/privatelink-standard.md#changes-that-can-break-connectivity).
Deleting or replacing an endpoint that has a DNS zone group deletes the group's
records ([DNS integration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration)).
Clients of those names then lose private resolution. Treat endpoint replacement
in a Terraform plan as a planned outage.

1. Confirm that the service, subresource and region support a private endpoint.
   Done when the service owner records the support.
2. Choose where the endpoint goes: a shared network or the consumer network.
   Done when the subnet has free addresses and an owner.
3. Choose the DNS zone and how records are created. This design recommends a DNS
   zone group, which ties the endpoint to its zone. Done when the DNS owner has
   listed every client network and resolver.
4. Create the endpoint and get the connection approved. Done when the connection
   state is Approved.
5. Control traffic to the endpoint. See [traffic control](#traffic-control).
   Done when an allowed source connects and a denied source does not.
6. Disable public access on the service where it allows this. Done when a
   connection over the public path fails.
7. Test from each client network. Done when the normal service name resolves to
   the endpoint's private IP address, a permitted identity gets access and an
   unpermitted identity is refused.

## Applicability and boundaries

Use this design when consumers require private access to a service. The service,
region, endpoint type and client network must support the chosen design. This
design recommends endpoint lifecycle and DNS integration. Service
authentication, authorisation, data protection and workload composition stay
with service and consumer owners. Hybrid connectivity, full DNS product
selection, ingress and application design are outside scope.

The design assumes someone can supply an approved network path, address
capacity, endpoint approval and service-specific DNS requirements. The platform
and service owners must confirm support, quotas, ownership and regional
availability before onboarding. Unsupported private access, or necessary public
access, needs a documented exception. Do not assume a workaround.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended: eligible client networks, service names, endpoint requests, DNS resolution and approval hand-off. Versions and eligibility TBD. | Network, DNS, service and consumer owners. Agreement unverified. |
| Variants and prerequisites | Endpoint in a shared or consumer network. DNS zones, links and forwarding follow the actual service and client design. Address capacity, routes and endpoint approval required. | Network and service owners. Supported variants unverified. |
| Service expectations | Availability, DNS response, support, capacity, recovery time (RTO), recovery point (RPO) and recovery targets TBD. No commitment. | Owners and agreement unverified. |
| Ownership and boundaries | The platform would operate agreed endpoint and DNS components. The service owner controls service access and the public setting. The consumer verifies client behaviour. | Actual split, escalation and service-level agreements TBD. |

## Requirements and traceability

These requirements cover this design and the existing guardrails (GR). They are
not enterprise approvals. Acceptance criteria, source-of-truth ownership and a
shared machine-readable traceability model are unverified.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| PSC-SRC-001 | [Programme](../../../COVERAGE.md), private connectivity and DNS topic. | Repository, 2026-12-08. Business requirements unverified. |
| PSC-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Existing repository requirements. Applicability assessed here. |
| PSC-SRC-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (architecture decision record), [workload design](hub-spoke-landing-zone.md). | ADR Recommended, 2026-12-07. Design 0.1. Not acceptance or deployment evidence. |
| PSC-SRC-004 | [Microsoft private endpoint DNS integration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration). | Opened and checked 2026-12-08. Supports private endpoint DNS, zone groups and peered-network design, with caveats. |
| PSC-SRC-005 | [Microsoft private endpoint DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns). | Opened and checked 2026-12-08 for zone names, zone sharing and `NXDOMAIN` behaviour. |
| PSC-SRC-006 | [Private endpoint overview](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview). | Opened and checked 2026-12-08 for approval, public access and limitations. |
| PSC-SRC-007 | [Network policies for private endpoints](https://learn.microsoft.com/en-us/azure/private-link/disable-private-endpoint-network-policy) and [Azure Firewall inspection](https://learn.microsoft.com/en-us/azure/private-link/inspect-traffic-with-azure-firewall). | Opened and checked 2026-12-08. Not tested. |
| PSC-SRC-008 | [Fallback to internet](https://learn.microsoft.com/en-us/azure/dns/private-dns-fallback). | Opened and checked 2026-12-08. Not tested. |
| PSC-SRC-009 | [Private resolver endpoints and rulesets](https://learn.microsoft.com/en-us/azure/dns/private-resolver-endpoints-rulesets). | Opened and checked 2026-12-08. Not tested. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| PSC-REQ-001 | Provide a private endpoint and DNS interface for eligible clients (PSC-SRC-001, 003). | Service and region support, onboarding and resolution criteria TBD. | PSC-DEC-001–002, [pattern](../../patterns/networking/privatelink-standard.md) (guidance only). | Test names and connections from each representative client network. Evidence missing. Network and service owners. |
| PSC-REQ-002 | Control private and public paths, including exceptions (PSC-SRC-002). | GR-001 approved flow matrix. Private endpoints and public disablement by default where supported. Approvals TBD. | PSC-DEC-001. Endpoint and public setting are separate. [Traffic control](#traffic-control). | Verify endpoint approval, expected denials and the actual public setting. Unverified. Security and service owners. |
| PSC-REQ-003 | Protect data and identities on service paths (PSC-SRC-002). | GR-002 approved encrypted transport and authorisation. Service criteria TBD. | PSC-DEC-001. Service identity is external. | Test TLS (Transport Layer Security) or approved transport, and a denied identity. Missing. Service and security owners. |
| PSC-REQ-004 | Maintain reliable DNS and endpoint lifecycle (PSC-SRC-001). | Service level objective (SLO), RTO, RPO, change and recovery criteria TBD. | PSC-DEC-002, operating model. | DNS failure, restoration and endpoint change tests missing. DNS and operations owners. |
| PSC-REQ-005 | Manage resource cost, capacity and scale (PSC-SRC-001–002). | GR-003 tag keys where supported. Approved values, traffic and budget TBD. | PSC-DEC-003. | Verify effective tags, limits, resolution performance and cost. No evidence. Governance and network owners. |

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and existing links | Owner and verification |
| --- | --- | --- | --- | --- |
| PSC-REQ-001–005, PSC-DEC-001–003 | This design 0.1 | Request and repository guardrails. Approved requirements record unverified. | See requirements and lifecycle mappings. | Network owner to confirm. |
| ADR-0001 | 2026-12-07 | [ADR](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended, not accepted. | PSC-DEC-001–002. Decision owner unconfirmed. | Architecture owner to review. |
| Private service access pattern | 0.2, guidance | [Pattern](../../patterns/networking/privatelink-standard.md). DNS and the registry endpoint have separate examples. Client traffic still needs testing. | PSC-REQ-001–002, 004. | Engineering and repository owners to agree module boundary and version. |
| VNet (virtual network) dependency | Pattern 0.1, buildable. [Module source](../../../infra/terraform/modules/networking/virtual-network/README.md) and [root](../../../infra/terraform/examples/virtual-network/README.md) exist. | Standalone VNet tested at commit `b7f4148` ([11 December evidence](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)). End-to-end connectivity unverified. | PSC-REQ-001. The module creates no endpoint or DNS. | Repository and engineering owners verify end-to-end paths. |
| GR-001–003 and control/test evidence | Repository guardrails. Working-tree revision unverified. | [Control coverage](../../standards/all-resources/coverage.yaml) is partial. [VNet control notes](../../../infra/policy-as-code/VNet.md) are not endpoint or DNS controls. | PSC-REQ-002–003, 005. | Policy owner to establish applicable coverage, command, date and revision. |

## Platform architecture

### Topology and flows

In this example the client uses Azure DNS and a private endpoint in a peered network.

![A client queries Azure DNS using a linked private zone. The client connects to the private endpoint in a peered network. The service stays outside both networks.](../../diagrams/private-endpoint-resolution.drawio.svg)

Clients using custom DNS need a forwarding path to a resolver that can see the zone. The [Private Link pattern](../../patterns/networking/privatelink-standard.md#topology-and-flows) describes the service connection.

[Edit the logical view in draw.io](../../diagrams/private-endpoint-resolution.drawio). Design example, 12 December 2026.

1. The consumer resolves the normal service name through its configured
   resolver. You must establish and test the DNS chain and the private answer.
2. The consumer sends traffic over an approved network path to the endpoint.
   Only a connection in the Approved state can send traffic (PSC-SRC-006). The
   service separately authenticates and authorises the caller.
3. Operators manage the endpoint, DNS records and links, and service settings
   through scoped management interfaces. Monitoring and policy are external
   dependencies. Creating an endpoint does not provide them.

Endpoint placement decides where the network interface sits. It does not deploy
the target service into that subnet. The endpoint must be in the same region and
subscription as its virtual network. The target can be in another region
(PSC-SRC-006).

A [service endpoint](https://learn.microsoft.com/azure/virtual-network/virtual-network-service-endpoints-overview)
is a different feature. It lets a service accept traffic from named virtual
network subnets, while the service name still resolves to a public address. This
design does not treat service endpoints or public endpoints as substitutes for
private endpoints.

Creating an endpoint alone does not prove DNS resolution, reachability, service
authorisation or disabled public access. The [Key Vault test](../../../infra/tests/azure/key-vault/evidence-2026-12-11.md)
created an endpoint and DNS zone group. It did not resolve the service name
or test a consumer connection.

**Connection approval.** Approval is not always a separate step by the service
owner. A requester who holds the target's
`privateEndpointConnectionsApproval/action` permission can be approved
automatically. Without that permission, the requester asks manually and the
resource owner approves (PSC-SRC-006). Recommended:

- Review who holds approval permission.
- Make sure requesters lack it, or require manual connections.
- Let only the DNS owner and deployment identity write to central zones.

### Traffic control

**An endpoint is not filtered or inspected by default.**

- Network policies are disabled on a subnet by default. Until you enable them,
  network security group (NSG) rules and user-defined routes (UDRs) do not apply
  to private endpoints there (PSC-SRC-007). Enable them for NSGs, routes or both.
- The endpoint adds a `/32` route, so traffic goes straight to it. A
  `0.0.0.0/0` route does not override it. An overriding route needs a prefix
  length equal to or larger than that of the endpoint's virtual network address
  space, with network policies enabled (PSC-SRC-007).
- To inspect with Azure Firewall, Microsoft recommends application rules,
  because the firewall then always applies source network address translation
  (SNAT). With network rules or a third-party appliance, configure SNAT to keep
  return traffic on the same path (PSC-SRC-007). The
  [overview](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview#limitations) describes an
  appliance tag that can remove this need.
- NSG flow logs are not available for inbound traffic to a private endpoint, and
  some regions lack these policy features (PSC-SRC-006). Check your region.

Recommended: add allow rules for named sources and ports, then an explicit deny.
Add routes only where inspection is required. The
[virtual network module](../../../infra/terraform/modules/networking/virtual-network/README.md)
fixes private endpoint network policies to `Enabled`. The composition mock checks that planned setting. Effective route and access checks remain separate.
See the pattern's [traffic control](../../patterns/networking/privatelink-standard.md#traffic-control).

### DNS design

For Azure SQL Database, the public service name is an alias (CNAME record)
for a `privatelink` name.
For example, `server1.database.windows.net` points to
`server1.privatelink.database.windows.net`. A private DNS zone named
`privatelink.database.windows.net` holds an A record, which maps that name to
the endpoint's private IP address. Clients keep using the normal name
(PSC-SRC-005).

For each service, the DNS owner should list:

- client-facing names
- private zone and record requirements
- endpoint lifecycle and zone ownership
- every resolver hop

Take zone names from Microsoft's current per-service table (PSC-SRC-005). Some
resource types share a zone name, such as Event Hubs, Service Bus and Relay in
the commercial cloud. For Event Hubs and Service Bus partitioned DNS, use the
zones the namespace's private link resources API requires. Keep legacy DNS while
clients use legacy endpoints (PSC-SRC-005).

For clients using Azure-provided DNS, link the private zone to each client
virtual network. For clients using a central resolver, link the zone to the
network where the resolver queries Azure DNS (PSC-SRC-004). Peering alone
does not supply name resolution.

Microsoft documents these rules and behaviours:

- Configure the on-premises conditional forwarder for the service's public
  suffix, such as `database.windows.net`. Send those queries to the Azure DNS
  Private Resolver inbound address or an Azure DNS forwarder (PSC-SRC-004).
- Do not share a private DNS zone linked to one Azure service with private
  endpoints of a different Azure service. Doing so deletes the initial A record
  (PSC-SRC-005).
- A linked private zone can answer `NXDOMAIN` ("name does not exist") for a
  resource whose private endpoint is registered elsewhere, because the zone
  holds no record for it (PSC-SRC-005). Inventory such resources before linking
  a zone.
- Fallback to internet addresses that case by retrying public resolution after
  `NXDOMAIN`. You set it per virtual network link (`NxDomainRedirect`). It is
  only for Private Link zones and needs API version 2024-06-01 or higher
  (PSC-SRC-008).
- A DNS zone group updates records when the endpoint changes. Deleting the
  endpoint deletes the group's records. A group holds up to five zones. More
  than one group on an endpoint is not supported (PSC-SRC-004).
- For one network with a common DNS setup, use a single endpoint for each
  private link resource, to avoid duplicate or conflicting records
  (PSC-SRC-006).

**Check the VPN gateway before linking a Blob Storage zone.** A missing
record can prevent the gateway reaching storage it needs. Microsoft
[recommends fallback on the gateway network link](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-vpn-faq)
in this case. Check which other clients use that link. Verify that private
workloads still resolve the intended endpoint and reject public access.

Clients using the same zone see the same record set. Separate endpoints for the same
resource, in consumer networks or a recovery region, need separate DNS scopes or
a record change at failover. Choose before adding the second endpoint. See
**Regional DNS choice** in the pattern's
[availability and recovery](../../patterns/networking/privatelink-standard.md#availability-and-recovery). Its options are
untested.

Review competing endpoint records, record deletion on endpoint changes, and
clients needing both private and public destinations. Public fallback, record
lifecycle and cross-network behaviour depend on the service and configuration.
Beyond the rules above, they are unverified here. Check Microsoft's caveats for
your service and resolver (PSC-SRC-004). Do not assume one zone or forwarding
setup fits all services or clients. Test answers,
negative responses and recovery from every relevant resolver context before
relying on a shared zone. These are local design checks, not a claim that one
DNS configuration is always correct.

### Azure DNS Private Resolver

[Azure DNS Private Resolver](https://learn.microsoft.com/azure/dns/dns-private-resolver-overview)
is a managed service for DNS resolution between Azure virtual networks and
on-premises environments, without running custom DNS servers. Microsoft states:

- An inbound endpoint gives on-premises or other private clients an IP address
  to forward queries to, for example to resolve Azure private DNS zones.
- An outbound endpoint and a forwarding ruleset send matching queries from
  linked virtual networks to other DNS servers. The longest suffix match wins.
- Resolution between Azure and on-premises needs ExpressRoute or a VPN.
- Each endpoint needs its own delegated subnet, from /28 to /24.
- A resolver uses one virtual network in its own region. Encrypted virtual
  networks, IPv6-enabled subnets and ExpressRoute FastPath are not supported.
- A ruleset cannot be linked to a virtual network in another region
  (PSC-SRC-009).

**Avoid a DNS loop.** If a rule's destination is a resolver inbound endpoint, do
not link that ruleset to the virtual network that holds the inbound endpoint
(PSC-SRC-009).

Recommended: consider the resolver where you need hybrid or conditional
forwarding, instead of self-managed DNS servers. Agree DNS ownership, endpoint
placement and regional failover before use. Limits, regions and cost need
checking. No resolver is deployed or implemented in this repository.

### Components, standards and interfaces

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Private endpoint | Recommended private path. PSC-REQ-001–003 | Service-specific resource, subresource, network placement and connection approval. Check service capability. | Network and service owners. Registry endpoint and DNS candidates exist. Integrated Azure evidence remains missing. |
| DNS zones, links and resolver | Resolve intended service names. PSC-REQ-001, 004–005 | Service-specific zone, record and client resolution path. Forwarding and on-premises dependencies where applicable. | DNS owner. PSC-SRC-004, configuration unverified. |
| Service public setting and identity | Restrict alternate paths and authorise callers. PSC-REQ-002–003 | Separate service configuration and roles. The endpoint does not supply these. | Service and identity owners. Configuration unverified. |
| Connectivity, telemetry and tags | Provide route, operations and attribution. PSC-REQ-001, 004–005 | [Hub platform](hub-spoke-platform.md), monitoring and governance dependencies. | Network, operations and governance owners. Integration unverified. |

Use the [private connectivity standard](../../standards/private-connectivity.md) alongside the [VNet standard](../../standards/virtual-network.md).

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Endpoint placement, scope, region and address capacity | Enterprise supplies approved scope. Network owner plans placement. Service owner approves. | [Landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) supports optional registry endpoints and DNS links. |
| Identity | Endpoint management and service authorisation | Identity team provides scoped access. Service owner approves permissions. Consumer uses an authorised identity. | Access and approval evidence missing. |
| Networking | Routes, peering and client resolution | Network and DNS teams provide the agreed path. Consumers verify from each client context. | Connectivity and effective resolution unverified. |
| Governance | GR-001–003, policy and exceptions | Governance and security review control scope. Service owner records any public access exception. | No live assignment or exception evidence. |
| Monitoring | Endpoint state, DNS failures and escalation | Operations defines signals and recovery. Service and consumer teams report impact. | Monitoring, retention and on-call unverified. |

## Technical design and decisions

The [workload design](hub-spoke-landing-zone.md) describes workload composition.
This document owns the shared endpoint and DNS contract.
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
remains Recommended. Its private-access and public-disablement defaults are
local guardrail recommendations, not universal Microsoft product requirements.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| PSC-DEC-001 | PSC-REQ-001–003 | Default to private endpoints for supported services and disable public access where configurable, with separately approved exceptions. Private connectivity adds endpoint and operational costs. Service authorisation remains required. | Recommended. ADR-0001 and GR-001/002. Actual service support and settings unverified. | Network, service and security owners unconfirmed. |
| PSC-DEC-002 | PSC-REQ-001, 004 | Design DNS with endpoint placement and every intended client resolution path, including per-network and per-region DNS scope. Shared DNS reduces duplication but increases blast radius and change coordination. | Recommended. PSC-SRC-004. No chosen resolver, regional DNS choice or tested records. | DNS and network owners unconfirmed. |
| PSC-DEC-003 | PSC-REQ-004–005 | Measure DNS and endpoint capacity, monitor changes, tag supported resources and allocate shared costs. | Recommended. GR-003. Targets and evidence missing. | Operations and FinOps (cloud cost management) owners unconfirmed. |

Any exception must identify scope, reason, risk, compensating controls,
approver, review or expiry, and approval evidence. No exception is approved. For
service-specific DNS and public-access behaviour, verify a current primary
source before design. PSC-SRC-004 does not prove universal service behaviour.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Endpoint in shared network | PSC-REQ-001, 004. PSC-DEC-002 | Shared operational ownership and approved client paths. | Central dependency. Routing, DNS and blast radius need testing. |
| Endpoint in consumer network | PSC-REQ-001, 004. PSC-DEC-002 | Consumer isolation or ownership needs. | More distributed endpoints and lifecycle work. One shared zone cannot answer differently for each network, so DNS scope must be designed. |
| Public access by exception | PSC-REQ-002. PSC-DEC-001 | Private path unsupported or justified. | Additional exposure. Compensating controls and formal approval required. |
| Service endpoint or other connectivity | PSC-REQ-001–002. PSC-DEC-001 | Service-specific requirements favour another design. | Different security and DNS model, not interchangeable with a private endpoint. Assess primary service documentation and a guardrail exception. |

## Security and threat model

Assets include DNS records, endpoint connections, service data paths and
management permissions. Boundaries include client to resolver, client to
endpoint, endpoint to service and operator to management. A formal threat
assessment and accepted residual risks were not identified.

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| PSC-THR-001: wrong DNS answer or stale record directs clients incorrectly | PSC-REQ-001, 004. [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | DNS owner controls records, links and change review. Consumer validates intended resolution. | Test each resolver and client path, negative answers and recovery. Evidence missing. | Stale or conflicting records. Acceptance unverified. |
| PSC-THR-002: unintended public or unauthorised service path | PSC-REQ-002–003. GR-001, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Service and security owners review endpoint approval (including automatic approval), public setting, identity and transport independently. | Test approved and denied connections, public exposure and authorisation. Missing. | Service-specific bypass risk. Acceptance unverified. |
| PSC-THR-003: DNS or endpoint failure affects multiple consumers | PSC-REQ-004–005 | Operations owner assesses shared dependencies, capacity and recovery. | Failure, restoration and load exercises missing. | Recovery risk and owner acceptance unverified. |
| PSC-THR-004: endpoint to an unapproved or other-tenant resource sends data out | PSC-REQ-002. GR-001 | The remote resource owner approves, so your target approval does not protect. Network and security owners restrict who can create endpoints, review targets and activity logs, and deny or alert on out-of-scope targets. | Test that an unapproved target is denied or alerted. Not run. | No repository control exists. Acceptance unverified. |
| PSC-THR-005: endpoint traffic is unfiltered or bypasses inspection | PSC-REQ-002. GR-001 | Network owner applies [traffic control](#traffic-control). | Test denied sources and the inspection path. Not run. | Network rules do not authorise users. Acceptance unverified. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| PSC-REQ-001–002, 004 | [Private service access with Azure Private Link and private DNS](../../patterns/networking/privatelink-standard.md), guidance only. | Endpoint, DNS, approval, traffic control and recovery guidance. The platform still owns integration, resolution and end-to-end tests. | The registry example has no end-to-end policy controls. Define service and subresource, placement, DNS ownership and approval with the engineering owner. |
| PSC-REQ-001 | [VNet pattern](../../patterns/networking/virtual-network.md), buildable. | Network dependency only: one VNet and its listed subnets. No endpoint, DNS or connectivity. | Address capacity, supplied security groups and separate network controls. |
| PSC-REQ-003, 005 | No generic service authorisation, DNS operation or endpoint cost pattern identified. | Service and governance dependencies stay external. | Confirm service-specific controls, telemetry and allocation. |

## Well-Architected Framework and evidence

This is a platform design lens, not certification. Recommendations and targets
below are local.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | PSC-REQ-004, PSC-DEC-002. PSC-SRC-004. | Shared DNS failure domain. Recovery and targets unverified. | [Private endpoint DNS integration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration). |
| Security | PSC-REQ-002–003, PSC-DEC-001. GR-001/002. | Private connectivity does not replace identity, encryption or public-setting review. Tests missing. | PSC-SRC-006 and 007. Service-specific security claims unverified. |
| Cost Optimization | PSC-REQ-005, PSC-DEC-003. GR-003. | Shared versus distributed endpoint cost and attribution unmeasured. Also price DNS, forwarding, data, cross-region traffic, inspection and logs, and remove orphaned endpoints. | [Pattern cost drivers](../../patterns/networking/privatelink-standard.md#well-architected-framework-and-evidence). Pricing and service limits unverified here. |
| Operational Excellence | PSC-REQ-004, PSC-DEC-002. Operating model. | Record and endpoint lifecycle spans teams. The candidate runbook exists. Its operating checks remain untested. | PSC-SRC-004 for DNS integration context. |
| Performance Efficiency | PSC-REQ-005, PSC-DEC-003. | DNS and network path capacity depend on client and service. No benchmark. | Regional support and limits unverified. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review placement, address capacity, DNS path, network policies, routes and endpoint lifecycle. | Service owner confirms support, connection approval and public setting. Consumer provides names and representative clients. | Contract and positive and negative tests unverified. |
| Operations | Monitor endpoint state, DNS and changes. Restore shared components. | Service owner handles service access. Consumer reports impact and tests recovery. | Candidate runbook exists. SLOs, alert routes and rehearsals remain open. |
| Change and transition | Inventory affected clients and records, assess compatibility, stage changes and set rollback triggers. Plan endpoint replacement as an outage, because a zone group's records are deleted with the endpoint. | Consumers test resolution and access. Service owner approves changes. | Migration and rollback feasibility unverified. Stop and escalate if reversal is unsafe. |
| Exceptions and deprecation | Track approval, expiry, notice and dependency inventory. | Accountable owner accepts risk. Consumers migrate. | Approvals, notice and support period missing. |
| Offboarding | Remove authorised links, records and endpoints only after dependency review. Deleting an endpoint with a zone group deletes its records. Retain or dispose of records as agreed. | Service and consumer owners confirm no remaining dependency and authorise removal. | Evidence and retention policy unverified. |

## Deployment and guardrails

| Requirement ID | Pattern and component | Deployment root | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| PSC-REQ-001–005 | [Guidance pattern](../../patterns/networking/privatelink-standard.md). The DNS module creates a new zone and explicit links. | [DNS](../../../infra/terraform/examples/private-dns-zone/README.md) and [registry endpoint](../../../infra/terraform/examples/private-endpoint/README.md) examples run separately. [Landing-zone composition](../../../infra/terraform/environments/reference-landing-zone/README.md) connects manual registry endpoint requests to a new or existing private DNS zone. | Service support, endpoint approval, DNS, routes, identity, region, tags and protected state required. Both examples pin AzureRM 4.81.0. | No test of shared DNS and consumer connectivity. Engineering owner. |
| PSC-REQ-001 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md), separate dependency only. | [Single-service VNet root](../../../infra/terraform/examples/virtual-network/README.md). | IPv4 address space, resource group, region and tags. Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root. Protected backend required. | Not verified end to end. No connectivity evidence. Engineering owner. |

The Key Vault, Event Hubs and PostgreSQL modules each create a private endpoint
for their own service and take an existing private DNS zone ID. None of them
creates the shared zones, links or forwarding.

Modules are flat and do not call siblings. Cross-domain composition belongs only
in the reference landing zone. Agree backend ownership, locking, recovery and
state migration before use. Do not use a local-state fallback or let multiple
states manage one resource. Coordinate implementation through the repository
owner.

No generic private endpoint or DNS control exists. Some per-service controls are
partial, as recorded in the
[coverage register](../../standards/all-resources/coverage.yaml).

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| PSC-REQ-001–002, GR-001: private paths and DNS | No generic endpoint/DNS check. Public access checks: [PostgreSQL](../../../infra/policy-as-code/checkov/postgresql/checks/GR_001_postgresql_public_access.py), [Event Hubs](../../../infra/policy-as-code/checkov/event-hubs/checks/GR_001_event_hubs_network.py), [Container Registry](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py). | No generic policy or test. Per-service: [PostgreSQL](../../../infra/policy-as-code/opa/postgresql/GR_001.rego), [Event Hubs](../../../infra/policy-as-code/opa/event-hubs/GR_001.rego), [Container Registry](../../../infra/policy-as-code/opa/acr/GR_001.rego). | Per-service definitions only. Assignment not established. | These do not prove endpoint existence, DNS, routing or reachability, or cover other services. Network and policy owners test actual paths, DNS and public setting. |
| PSC-REQ-003, GR-002: encrypted transport | No generic endpoint/DNS transport check. TLS checks: [PostgreSQL](../../../infra/policy-as-code/checkov/postgresql/checks/GR_002_postgresql_tls.py), [Event Hubs](../../../infra/policy-as-code/checkov/event-hubs/checks/GR_002_event_hubs_tls.py). | No generic policy or test. Per-service: [PostgreSQL](../../../infra/policy-as-code/opa/postgresql/GR_002.rego), [Event Hubs](../../../infra/policy-as-code/opa/event-hubs/GR_002.rego). | Per-service definitions only. Assignment unverified. | Partial. The Container Registry GR-002 check is not a TLS check. Verify actual service transport and identity. Security and policy owners. |
| PSC-REQ-005, GR-003: tag metadata | Endpoint tags checked by per-service suites (such as [PostgreSQL](../../../infra/policy-as-code/checkov/postgresql/checks/GR_003_postgresql_tags.py), [Event Hubs](../../../infra/policy-as-code/checkov/event-hubs/checks/GR_003_event_hubs_tags.py), Blob Storage, Service Bus and Key Vault per [coverage.yaml](../../standards/all-resources/coverage.yaml)). [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) is VNet-only. No generic endpoint or DNS check. | [PostgreSQL](../../../infra/policy-as-code/opa/postgresql/GR_003.rego) and [test](../../../infra/policy-as-code/opa/postgresql/GR_003_test.rego), [Event Hubs](../../../infra/policy-as-code/opa/event-hubs/GR_003.rego) and [test](../../../infra/policy-as-code/opa/event-hubs/GR_003_test.rego) (plus Blob Storage, Service Bus and Key Vault suites). VNet [rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego) and [test](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego) are partial. | [PostgreSQL](../../../infra/policy-as-code/azure-policy/postgresql/GR-003-postgresql-tags.json) and [Event Hubs](../../../infra/policy-as-code/azure-policy/event-hubs/GR-003-event-hubs-tags.json) definitions do not cover manual endpoint connections or reject whitespace. [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json) defaults to Audit. Assignment unverified. | Partial. Does not prove approved values or cost allocation. [VNet notes](../../../infra/policy-as-code/VNet.md). No tests run here. Policy and governance owners. |

Control files are not test evidence, or proof of equivalent scope, live
assignment or enforcement. Service-specific exceptions and non-taggable resource
attribution need separate review.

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

The current [pattern](../../patterns/networking/privatelink-standard.md), [module](../../../infra/terraform/modules/networking/private-endpoint/README.md), [example](../../../infra/terraform/examples/private-endpoint/README.md) and [runbook](../../runbooks/private-connectivity-operations.md) are scoped candidates. Registry endpoints and private DNS zones can be composed in the landing-zone root. Generic resolvers, service public settings, identities and live path checks remain external.

The named `PSC_STD_006_endpoint_subnet_policies` assertion checks planned configuration. It does not establish effective access or recovery in Azure.

Follow the pattern requirement dispositions and numbered runbook checks. Keep unperformed client, denial, telemetry, performance and recovery checks open.

## Endpoint policy verification

The [VNet module](../../../infra/terraform/modules/networking/virtual-network/main.tf) fixes `private_endpoint_network_policies` to `Enabled` on its subnets.
The [composition mock](../../../infra/terraform/environments/reference-landing-zone/tests/network_composition.tftest.hcl) names `PSC_STD_006_endpoint_subnet_policies`.
It checks planned settings, not effective NSG enforcement, route selection, service support or regional availability.
Retain the client, denied-path, return-route, DNS and inspection checks for the selected service.

## Promotion gates and acceptance

These gates are examples for the repository owner to agree. They are not
approved governance statuses.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Are scope, requirements, service contract, sources and gaps reviewable? | Network and architecture owners. Review unverified. |
| Architecture approval | Are DNS, service, security, operations and residual risks accepted? | Architecture, security, service and operations reviewers. Approvals missing. |
| Deployable | Are implementations, dependencies, tests, controls and runbooks verified? | Engineering, security and operations reviewers. Evidence missing. |

Approval, deployability and separately authorised environment verification are
distinct. Architecture approval does not require deployment in every environment
and does not prove a working endpoint.

## Validation checklist

- [ ] Confirm service support, sources, owners, measurable criteria and contract.
- [ ] Review endpoint placement, client DNS paths, controls and threat model.
- [ ] Confirm the normal service name resolves to the endpoint's private IP from each client network.
- [ ] From an approved client, use the service hostname and an authorised
  identity to read test data. Repeat with an identity lacking the data role.
  Confirm a service authorisation failure, not a DNS error or timeout.
- [ ] From outside the private path, use the authorised test identity to
  confirm the service rejects public access where required. Record the
  network decision separately from the identity result.
- [ ] Test denied sources and any inspection path with subnet network policies enabled.
- [ ] Confirm an endpoint to an unapproved target is denied or alerted.
- [ ] Assess all Well-Architected Framework pillars, capacity, cost, recovery and service-specific limits.
- [ ] Verify implementation and guardrail lifecycle tests at a recorded revision.
- [ ] Agree change, rollback, offboarding and separate promotion reviews.

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| PSC-OPEN-001 | PSC-REQ-001, PSC-DEC-001–002 | No agreed service contract, endpoint placement, DNS ownership or client inventory. | Network, DNS and service owners | Agree variants, interface and acceptance with consumers. Date TBD. | Open |
| PSC-OPEN-002 | PSC-REQ-002–003, GR-001–002 | Service support, public settings, transport, identity and exceptions not verified. | Service and security owners | Verify primary service sources and test permitted and denied paths after authorisation. | Open |
| PSC-OPEN-003 | PSC-REQ-001–005, GR-001–003 | Endpoint integration, deployed DNS evidence and lifecycle controls remain open. The pattern is guidance only. | Repository, engineering and policy owners | Implement and test within role boundaries. Revision and date TBD. | Open |
| PSC-OPEN-004 | PSC-REQ-004–005 | DNS recovery, monitoring, cost and capacity targets unagreed. | DNS, operations and FinOps owners | Exercise failure, restoration and allocation after agreement. Evidence TBD. | Open |
| PSC-OPEN-005 | PSC-SRC-004 | Source checked 2026-12-12. Service-specific caveats and limits remain unverified. | Evidence verifier and network owner | Check chosen service behaviour and limits. Date TBD. | Open |
| PSC-OPEN-006 | PSC-REQ-004, PSC-DEC-002 | No per-network or regional DNS scope chosen for more than one endpoint to a resource. | DNS and network owners | Choose, name who runs it and include it in the failover test. Date TBD. | Open |

## Related artefacts and sources

- [Private service access pattern](../../patterns/networking/privatelink-standard.md), guidance only.
- [Hub platform](hub-spoke-platform.md) and [workload design](hub-spoke-landing-zone.md).
- [Networking pattern index](../../patterns/networking/README.md),
  [VNet pattern](../../patterns/networking/virtual-network.md) and
  [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).
  The guide does not select private endpoint or DNS products. No dedicated
  service guide identified.
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md),
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- Microsoft Learn: [private endpoint DNS integration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration)
  and [private endpoint DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns),
  checked 2026-12-12. Behaviour untested and limits unverified. Other
  pages are listed as PSC-SRC-006 to 009.
