---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure NAT Gateway outbound connectivity platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.1 |
| Domain | Networking; security, governance and management dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; Microsoft Learn sources checked on that date; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Other cited
statements describe documented product behaviour, which has not been tested in
Azure.

## Problem

Workloads in private subnets need a deliberate, predictable and scalable way to
start connections to the internet. Relying on implicit outbound access gives no
controlled address and no capacity plan. For virtual networks created with API
versions released after 31 March 2026, new subnets are private by default, so
an explicit outbound method is needed
([default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)).

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable explicit outbound connectivity | NAT-SRC-001 | Authoring request; not an approved requirements record |
| Controlled and documented egress paths | NAT-SRC-002, GR-001 | Repository guardrail |
| Encrypted transport remains an application duty | NAT-SRC-002, GR-002 | Repository guardrail |
| Cost metadata and shared charges | NAT-SRC-002, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- outbound connections use known public IP addresses;
- source network address translation (SNAT) capacity is planned and monitored;
- no unsolicited inbound internet connections are accepted through the gateway
  ([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)).

## Scope

### Applicability

Use this design where subnets need outbound internet access from stable
addresses. **Microsoft recommends** NAT Gateway for outbound connectivity and
for production workloads
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview),
[design guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design)).

NAT Gateway does not inspect or filter by destination. Where that is required,
pair it with a firewall
([secure NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/secure-nat-gateway));
see [network security and inspection](network-security-inspection-platform.md).

Do not use it, or assess another design first, where:

- traffic is force-tunnelled to a virtual appliance or gateway, which bypasses
  the gateway
  ([design guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design));
- the network is a secured Virtual WAN hub
  ([resource](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource));
- the subnet is a gateway subnet, contains SQL Managed Instance or has Basic
  SKU resources
  ([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)).
  Basic public IP addresses were retired on 30 September 2025
  ([Basic IP guidance](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/public-ip-basic-upgrade-guidance));
- the workload needs IP fragmentation, or connections that survive VM live
  migration
  ([resource](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource));
- the workload uses active FTP, which is not compatible. Passive FTP may fail
  with more than one public IP address. Outbound SMTP on TCP port 25 is blocked
  by the platform
  ([troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity)).

Region, SKU, address count, demand, thresholds, targets and owners are adopter
inputs.

### Inclusions

The gateway, its public IP addresses or prefixes, subnet association, routing
interaction, SNAT capacity, zones, monitoring and operating boundaries.

### Exclusions

Inbound publishing (see
[regional traffic management](regional-traffic-management-platform.md)),
firewall policy, private access to Azure services (see
[private service connectivity](private-service-connectivity-platform.md)),
virtual network design and workload connection handling.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component, deployment root and controls | NAT-OPEN-003 | Engineering role, TBD |
| Requirements register entry | NAT-OPEN-001 | Architecture role, TBD |
| Egress flow inventory and threat model | NAT-REQ-002, NAT-OPEN-004 | Security role, TBD |
| Alerting and SNAT exhaustion runbook | NAT-REQ-003, 005, NAT-OPEN-005 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Subnets onboarded to a gateway; published outbound addresses. Eligible consumers TBD. | Network and consumer owners; agreement unverified. |
| Variants and prerequisites | Gateway on a workload subnet, or on a firewall subnet. Consumers supply destinations, protocols and connection demand. | Network owner; inputs unverified. |
| Service expectations | Availability, support hours, address change notice, capacity and RTO TBD; no commitment. | Platform owner; agreement unverified. |
| Ownership and boundaries | Platform operates gateway and addresses; consumers own application connection behaviour and destination allow-lists. | Hand-offs unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. No
requirement register exists for NAT Gateway; the table moves to
`architecture/requirements/` when one is created.

| Source ID | Source | Verification status |
| --- | --- | --- |
| NAT-SRC-001 | Request to author a NAT Gateway platform design | Not a versioned record; business requirements unverified |
| NAT-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here |
| NAT-SRC-003 | Microsoft Learn pages linked in this document | Checked 2026-12-08; not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| NAT-REQ-001 | Provide explicit outbound access from known addresses (NAT-SRC-001) | Published address list matches observed source addresses | NAT-DEC-001 | Egress address test missing |
| NAT-REQ-002 | Limit egress to documented needs (NAT-SRC-002) | GR-001 flow record; direct-egress exceptions approved | NAT-DEC-001–002 | Permitted and denied path tests missing |
| NAT-REQ-003 | Provide enough connection capacity (NAT-SRC-001) | Peak connections, destinations, throughput and headroom TBD | NAT-DEC-003 | Load test and metrics missing |
| NAT-REQ-004 | Withstand zone failure as required (NAT-SRC-001) | Availability and recovery targets TBD | NAT-DEC-004 | Failure exercise missing |
| NAT-REQ-005 | Detect failure and exhaustion (NAT-SRC-001) | Alert thresholds and response times TBD | NAT-DEC-005 | Alert test missing |
| NAT-REQ-006 | Attribute and control cost (NAT-SRC-002) | GR-003 tag values and budget TBD | NAT-DEC-003, 005 | Cost evidence missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.1,
2026-12-08; owner TBD. They have not been rendered or visually reviewed and use
generic shapes.

### Context and logical view

**NAT Gateway platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/nat-gateway-platform-logical.mmd).

```mermaid
flowchart LR
  subgraph vnet["Trust boundary: virtual network (external)"]
    workload["External: workload in private subnet"]
  end
  nat["Recommended: NAT gateway and public IP addresses"]
  internet["External: internet destinations"]
  paas["External: Azure services over private endpoints"]
  monitor["Recommended: metrics and alerts"]

  workload -->|"outbound TCP or UDP"| nat
  nat -->|"translated source address"| internet
  workload -->|"private path, not through NAT"| paas
  nat -.->|"platform metrics"| monitor
```

Text description: a workload in a private subnet starts connections that leave
through the NAT gateway with one of its public addresses. Traffic to private
endpoints does not use the gateway. Metrics feed separately configured alerts.

### Deployment view

**NAT Gateway platform, deployment view with central inspection.** Status:
recommended variant, not deployed.
[Source](../../diagrams/nat-gateway-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph region["Azure region (adopter input)"]
    subgraph spoke["Spoke virtual network (external)"]
      workload["External: workload subnet with route to firewall"]
    end
    subgraph hub["Hub virtual network (external)"]
      subgraph fwsubnet["AzureFirewallSubnet"]
        firewall["External: Azure Firewall"]
      end
    end
    nat["Recommended: NAT gateway associated with AzureFirewallSubnet"]
    pip["Recommended: public IP prefix"]
  end
  internet["External: internet"]

  workload -->|"user-defined route over peering"| firewall
  nat -.->|"associated with"| fwsubnet
  pip -.->|"attached to"| nat
  firewall -->|"outbound through NAT gateway"| internet
```

Text description: spoke traffic is routed to the firewall in the hub. The NAT
gateway associated with the firewall subnet supplies the outbound addresses.
Without central inspection, the gateway is associated directly with each
workload subnet that needs it. Deployment tooling and state placement are not
designed (NAT-OPEN-003).

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| NAT-DEC-001 | NAT-REQ-001–002 | Make subnets private and give outbound access only to those that need it. Configure that access before changing an existing subnet; see [private subnets](#private-subnets). More explicit work per subnet. | Recommended; [secure NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/secure-nat-gateway). | TBD |
| NAT-DEC-002 | NAT-REQ-002 | Where central inspection is required, route through the firewall and attach NAT to the firewall subnet; otherwise attach to workload subnets. Central egress adds cost, latency and a shared dependency. | Recommended; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended and does not decide egress. | TBD |
| NAT-DEC-003 | NAT-REQ-003, 006 | Size addresses from measured demand and use a public IP prefix for allow-listing. Fix connection handling before adding addresses. | Recommended; demand unmeasured. | TBD |
| NAT-DEC-004 | NAT-REQ-004 | Prefer StandardV2 where the region and workload support it. Newer SKU with known issues and no in-place upgrade. | Recommended, following Microsoft; adopter confirms. | TBD |
| NAT-DEC-005 | NAT-REQ-005–006 | Alert on datapath, failed connections and connection volume; enable flow logs only for a stated need. | Recommended; thresholds not agreed. | TBD |

No ADR records a NAT Gateway decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Firewall or appliance without NAT | NAT-REQ-002–003, NAT-DEC-002 | Inspection is required and its SNAT capacity is enough | One fewer resource; capacity is that of the appliance. |
| Load balancer outbound rules | NAT-DEC-001 | An existing design already uses them | NAT Gateway takes precedence once attached. |
| Instance-level public IP | NAT-DEC-001 | Not preferred for outbound | Address and exposure managed per VM. |
| Standard, one per zonal stack | NAT-REQ-004, NAT-DEC-004 | StandardV2 unavailable or unsuitable, and workloads are zonal | A subnet and gateway per zone to operate. |
| No internet egress | NAT-REQ-002 | Only private dependencies | Smallest exposure; use private endpoints. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### SKUs and limits

From [NAT Gateway SKUs](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-sku)
and the
[resource page](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource).

| Attribute | Standard | StandardV2 |
| --- | --- | --- |
| Zones | Zonal or nonzonal; no zone redundancy | Zone-redundant |
| Bandwidth | 50 Gbps, split 25 Gbps per direction | 100 Gbps per gateway, 1 Gbps per connection |
| Packets per second | 5 million, 2.5 million each way | 10 million, 100,000 per connection |
| Public addresses | 16 IPv4 (`/28` prefix) | 16 IPv4 and 16 IPv6 (`/28`, `/124`) |
| Protocols | TCP, UDP | TCP, UDP, ICMP echo |
| Other | | IPv6, NAT64 (needs third-party DNS64), flow logs, DDoS protection (preview) |

- Both support 50,000 connections per public IP address to each destination and
  2 million connections in total; beyond the limit new connections fail.
- Each public IP address provides 64,512 SNAT ports, shared by all attached
  subnets.
- A gateway serves one virtual network and up to 800 subnets.
- A Standard gateway cannot be upgraded to StandardV2.
- StandardV2 needs StandardV2 public IP addresses; Standard public IPs and
  custom (bring your own) prefixes are not supported.
- Neither SKU supports public IP addresses with the Internet routing
  preference.
- Both SKUs are the same price.

StandardV2 is not available in every region. Microsoft documents known issues:
it disrupts IPv6 outbound connections made with load balancer outbound rules,
and adding it may interrupt existing load balancer, firewall or instance public
IP connections. Adding it together with a service endpoint to a subnet with a
running VM in one operation might fail
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)).

For AKS, a user-assigned StandardV2 gateway is supported; a managed one is in
preview. The [private AKS pattern](../../patterns/containers/private-aks.md)
uses user-defined routing as its baseline, so NAT egress there needs review
under GR-001.

### Topology, routing and precedence

A subnet can have only one NAT gateway, and a gateway cannot span virtual
networks. No route table entry is needed. The gateway does not work until both
a public IP address and a subnet are attached
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview),
[troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity)).

Documented outbound precedence, highest first
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)):

1. user-defined route to a virtual appliance or virtual network gateway;
2. NAT gateway;
3. instance-level public IP address on a VM;
4. load balancer outbound rules;
5. default system route.

A user-defined route with next hop `Internet` still uses the gateway. Load
balancers and instance public IPs still handle inbound-originated flows
([design guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design)).
Internal load balancer backends need explicit outbound access, which NAT
Gateway can provide. App Service can use it through virtual network integration
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview));
see the [App Service platform](../compute/azure-app-service-platform.md).

**Hub-and-spoke.** A hub gateway does not serve spoke subnets directly, because
a gateway cannot span networks. Spokes reach it through a hub appliance or
firewall. When the gateway is on `AzureFirewallSubnet`, no extra route is
needed for the firewall to use it, and spoke routes to the firewall stay.
Microsoft's guidance is to use StandardV2 with a zone-redundant firewall
([firewall integration](https://learn.microsoft.com/en-us/azure/firewall/integrate-with-nat-gateway)).
See the [hub-and-spoke platform](hub-spoke-platform.md).

### Private subnets

From
[default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access):

- the private default applies to new virtual networks created with API versions
  released after 31 March 2026; existing virtual networks are not changed;
- tools that specify older API versions, which can include Terraform, continue
  to set `defaultOutboundAccess` as null, so set it explicitly and check the
  module's API version;
- for an existing subnet that is not private, plan and configure explicit
  outbound connectivity **before** changing it to private;
- existing VMs need to be stopped and deallocated after their subnet changes;
- some services do not work on a VM in a private subnet without explicit
  outbound access, for example Windows Activation and Windows Update;
- configured routes with next hop type `Internet` break in a private subnet.

The NAT Gateway overview says such a route still uses an attached gateway
([precedence](#topology-routing-and-precedence)). How the two statements
combine was not checked. Inventory these routes and test them before changing a
subnet.

The repository
[VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
turns default outbound access off and can associate an existing NAT gateway
with a subnet.

### Network security and private access

Network security groups on the workload subnet or network interface still
filter outbound traffic
([troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity)).
Design rules there, not on the gateway.

The gateway's public address is not used for Private Link or service endpoint
traffic, or for access to a storage account in the same region. Do not rely on
an egress address allow-list for those paths.

**Microsoft recommends**
([secure NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/secure-nat-gateway)):
private subnets; association only with subnets that need internet access; a
public IP prefix for predictable allow-listing; Private Link for platform
services instead of NAT; and TLS in the application, because the gateway works
at layer 4. DDoS protection with StandardV2 is in preview, is not supported
with Standard, and is configured on the virtual network or public IP rather
than the gateway.

### Identity and access

NAT Gateway is managed through the Azure management plane. No data plane
identity was found in the pages checked. **Microsoft recommends** the Network
Contributor role for management and a Delete lock on production gateways
([secure NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/secure-nat-gateway)).
Role scope, activation and review are adopter inputs.

### Capacity and connection handling

No ramp-up or scale-out operation is needed
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview));
capacity grows with the number of public addresses
([design guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design)).

**Microsoft recommends**
([troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity))
connection pooling and reuse, retries with back-off, keepalives and Private
Link. Adding SNAT ports without understanding the cause of demand should be a
last resort. Splitting subnets across gateways is another option.

The TCP idle timeout is 4 to 120 minutes, default 4; UDP is fixed at 4 minutes.
Microsoft does not recommend raising the TCP timeout above the default. Port
reuse timers are documented (65 seconds after FIN, 16 after RST, 30 half-open,
65 for UDP), but Microsoft says not to depend on specific timers
([resource](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource)).

### Zones and regional resilience

From
[reliability in NAT Gateway](https://learn.microsoft.com/en-us/azure/reliability/reliability-nat-gateway):

- **Microsoft recommends** StandardV2 for automatic zone redundancy in
  supported regions; flows in a failed zone drop and clients must retry;
- a Standard gateway with no zone is nonzonal, which Microsoft does not
  recommend; the default is no zone
  ([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview));
- the zone choice cannot be changed after deployment;
- a failure of a zonal gateway's zone affects VMs in every zone that use it;
  for zonal designs, use a subnet and gateway per zone;
- a zonal Standard gateway needs a zone-redundant or same-zone public IP;
- the service is regional: deploy independent gateways in each region;
- the SLA applies only with two or more healthy VMs and excludes SNAT port
  exhaustion. The SLA percentage was not checked.

A second region has different outbound addresses, so destination allow-lists
must include both before a failover.

### Monitoring

Metrics are `ByteCount`, `DatapathAvailability`, `PacketCount`,
`PacketDropCount`, `SNATConnectionCount` and `TotalConnectionCount`, for both
SKUs. They cannot be exported through diagnostic settings, so alert on the
metrics directly
([metrics](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-metrics)).

| Signal | Microsoft's recommended alert, a starting point for the adopter |
| --- | --- |
| Datapath availability | Below 90% over 15 minutes |
| Failed SNAT connections | `SNATConnectionCount` with `ConnectionState` = `Failed` above 0; evaluate every minute over 5 minutes |
| Connection volume | `TotalConnectionCount` above 1,600,000, which is 80% of the limit |

[Resource Health](https://learn.microsoft.com/en-us/azure/nat-gateway/resource-health)
uses different levels: Degraded when datapath availability is below 80% and
above 25% over 15 minutes, and Unavailable below 25%. A gateway can therefore
raise the 90% alert while still reported healthy.

Flow logs are StandardV2 only: category `NatGatewayFlowlogsV1`, sent through
diagnostic settings with a one-minute window. Their dropped-packet fields do not
include failures to establish a connection, such as those caused by SNAT port
exhaustion
([flow logs](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-flow-logs)),
so they do not replace the failed connection alert. Network Insights provides a
topology view and dashboard. See the
[central monitoring pattern](../../patterns/management/central-monitoring.md)
and the [Network Watcher platform](../management/network-watcher-platform.md).

### Cost

- Standard and StandardV2 gateways are the same price, and zone support adds no
  surcharge.
- StandardV2 flow logs carry an additional monthly fee, prorated hourly
  ([flow logs](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-flow-logs)).
  Whether log ingestion is billed on top was not checked.
- Hourly, data processing, public IP and bandwidth charges were not checked.
  Confirm the meters on the current price list before budgeting.

### Operational changes

- Removing a public IP address ends its active connections; detaching a subnet
  also disrupts traffic. **Microsoft recommends** making such changes in
  maintenance windows
  ([troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity)).
- Existing flows keep their old outbound path after a gateway is added, until
  they are re-established, subject to the StandardV2 known issues above.
- Azure CLI and PowerShell updates replace the whole public IP list, so supply
  every address that must remain. Deleting a gateway keeps its public IP
  ([manage NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/manage-nat-gateway)).

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| StandardV2 region exclusions | The overview and SKU pages list one set of unsupported regions; design guidance lists a different, longer set | Verify the target region; the SKU page is newer |
| ICMP | The overview lists ICMP for NAT Gateway generally; the SKU table lists it for StandardV2 only | Follow the SKU table |
| Standard zones | The SKU table says availability zones are not supported, while the same page calls Standard zonal | Read as no zone redundancy |
| Private subnet date | Some NAT pages give 31 March 2026 without the API version condition | Follow the default outbound access page |
| `SNATConnectionCount` | The metrics page describes it both as concurrent active connections and as new connections | Test before setting capacity alerts on it |
| Not checked | SLA percentage, pricing meters, how the zone policy treats StandardV2, current Terraform support for StandardV2 | Verify before use |

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| NAT gateway | Outbound translation; NAT-REQ-001, 003–004 | Subnet association | Owner TBD; no component |
| Public IP addresses or prefix | Known source addresses; NAT-REQ-001, 003 | Consumer and destination allow-lists | Network owner; unverified |
| Private subnets, rules and routes | Egress control; NAT-REQ-002 | [VNet pattern](../../patterns/networking/virtual-network.md) covers the network and subnets only | Network and security owners; unverified |
| Metrics, alerts and flow logs | Detection; NAT-REQ-005 | Azure Monitor | Operations owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Region, resource groups and state | Enterprise supplies scope; platform operates gateways | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Management roles | Identity team assigns; platform reviews | Untested |
| Networking | Private subnets, routes, firewall and DNS | Network owner supplies; consumers state destinations | Untested |
| Governance | Tags, policy scope, egress exceptions | Governance and security owners review | No assignment |
| Monitoring | Alerts, flow logs, incident routing | Operations supplies; consumers report failures | Thresholds TBD |

## Security and threat model

Assets are outbound traffic, public IP addresses that third parties trust,
routing configuration and flow records. Trust boundaries are workload to
internet and operator to management plane. No formal threat model or risk
acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| NAT-THR-001: data leaves to an unapproved destination | NAT-REQ-002, GR-001 | Limited association, outbound rules, firewall where required; network and security owners | Denied destination tests missing | NAT alone does not filter destinations; acceptance TBD |
| NAT-THR-002: inspection is not on the path as assumed | NAT-REQ-002, GR-001 | Review effective routes and precedence; network owner | Route test missing | Acceptance TBD |
| NAT-THR-003: SNAT exhaustion or limit reached | NAT-REQ-003, 005 | Pooling, address sizing, alerts; consumer and platform owners | Load test missing | Shared inventory lets one consumer affect others; acceptance TBD |
| NAT-THR-004: address change or deletion breaks access | NAT-REQ-001 | Public IP prefix, Delete lock, change control; platform owner | Change rehearsal missing | Acceptance TBD |
| NAT-THR-005: zone or region failure removes egress | NAT-REQ-004 | SKU and per-region design; operations owner | Failure exercise missing | Acceptance TBD |
| NAT-THR-006: traffic read or altered in transit | NAT-REQ-002, GR-002 | TLS in the application; consumer owner | Transport tests missing | Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [VNet pattern](../../patterns/networking/virtual-network.md) | [Private subnets](#private-subnets) | NAT-REQ-002 | Creates no NAT gateway, public IP or routes |
| [Private AKS](../../patterns/containers/private-aks.md) | [SKUs and limits](#skus-and-limits) | NAT-REQ-001–002 | Baseline uses user-defined routing; NAT is a reviewed variant |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring) | NAT-REQ-005 | NAT alerts not mapped |
| No NAT Gateway pattern exists | Gateway, addresses and capacity | NAT-REQ-001, 003–004, 006 | Engineering owner to define |

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for NAT Gateway
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of
product documentation, not a Microsoft assessment or certification. The
[Virtual Network service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network)
does not cover NAT Gateway as a service; it mentions considering gateways and
virtual networks across regions, and gives general network advice to use the
Standard IP SKU, limit public IP addresses and use infrastructure as code.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | NAT-REQ-003–004, NAT-DEC-004 | StandardV2, enough addresses, a gateway per region | StandardV2 known issues and region limits; targets missing |
| Security | NAT-REQ-002, NAT-DEC-001–002 | Private subnets, limited association, Private Link, lock | No destination filtering without a firewall |
| Cost Optimization | NAT-REQ-006, NAT-DEC-003, 005 | Private Link where suitable; flow logs only when needed | Charges largely unchecked |
| Operational Excellence | NAT-REQ-005, NAT-DEC-005 | Alerts, change windows, infrastructure as code | No component or runbook |
| Performance Efficiency | NAT-REQ-003, NAT-DEC-003 | SNAT inventory, connection pooling, per-SKU limits | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check subnet compatibility, associate and publish addresses | Supply destinations, protocols and demand; update allow-lists | No runbook |
| Operations | Alert, investigate exhaustion and manage capacity | Pool and retry connections; report failures | Thresholds TBD |
| Change and transition | Schedule address and association changes; plan SKU replacement | Test reconnection and new addresses | SKU and zone changes need a new gateway |
| Exceptions and deprecation | Record direct-egress exceptions and review dates | Accept risk through the accountable authority | None approved |
| Offboarding | Disassociate subnets; release or retain addresses | Confirm replacement path and remove allow-list entries | Evidence TBD |

## Deployment and guardrails

No NAT Gateway module, deployment root or Terragrunt unit exists in this
repository. The [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
accepts the ID of an existing gateway per subnet.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| NAT-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | [VNet controls](../../../infra/policy-as-code/VNet.md) check default outbound access is off and a security group is associated, with documented reserved-subnet exemptions | Gateway association, rules, routes and destinations unchecked; policy owner |
| NAT-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None applicable to the gateway | Application TLS verified by consumers |
| NAT-REQ-006, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for the gateway or public IPs; VNet tag checks cover the network only | Tag values and controls missing; governance owner |

Relevant built-in definitions, none assigned by this repository
([networking policy reference](https://learn.microsoft.com/en-us/azure/networking/policy-reference)):
"Subnets should be private", and "[Preview]: NAT gateway should be Zone
Aligned". The latter requires exactly one zone entry; check how it treats
StandardV2 before assigning it.

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Egress model, threat model, SKU choice and operating responsibilities | Architecture, security and operations; open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised egress, denial, capacity and alert tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm region, SKU, address count, demand, targets and owners.
- [ ] Recheck Microsoft sources, StandardV2 support and known issues.
- [ ] Verify effective routes, source addresses and denied destinations.
- [ ] Load test connection demand and trigger each alert.
- [ ] Rehearse address changes and zone or region failure.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| NAT-OPEN-001 | NAT-REQ-001–006 | Requirements, targets, owners and register entry missing | Architecture and repository owners | Open |
| NAT-OPEN-002 | NAT-SRC-003 | Source check done 2026-12-08 and its findings applied; nothing tested in Azure | Evidence verifier | Closed |
| NAT-OPEN-003 | NAT-DEC-001–005 | No component, deployment root, pattern or ADR; Terraform support for StandardV2 unchecked | Engineering and architecture owners | Open |
| NAT-OPEN-004 | NAT-THR-001–006 | No egress flow inventory, threat model or risk acceptance | Security owner | Open |
| NAT-OPEN-005 | NAT-REQ-005 | No agreed thresholds or exhaustion runbook | Operations owner | Open |

## Related artefacts and sources

- Reference architectures: [hub-and-spoke](hub-spoke-platform.md),
  [network security and inspection](network-security-inspection-platform.md),
  [private service connectivity](private-service-connectivity-platform.md),
  [Azure Bastion](azure-bastion-platform.md),
  [Power Platform integration](../integration/power-platform-azure-integration-platform.md).
- Patterns: [virtual network](../../patterns/networking/virtual-network.md),
  [private AKS](../../patterns/containers/private-aks.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Guardrails and ADR: GR-001, GR-002, GR-003 above;
  [ADR-0001, Recommended](../../adrs/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn sources are linked beside the claims they support.
