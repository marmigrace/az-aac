---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure NAT Gateway outbound connectivity platform

Azure NAT Gateway lets resources in a virtual network subnet start connections
to the internet from public IP addresses you choose. Use this design if you run
network platforms and subnets need outbound internet access. It does not publish
inbound services, and it does not filter destinations.

Decide these first:

1. Whether you need destination inspection by a firewall (NAT-DEC-002).
2. Which SKU (product tier), StandardV2 or Standard (NAT-DEC-004).
3. How many public IP addresses (NAT-DEC-003).

Then check [Applicability](#applicability) and follow the
[first build steps](#first-build-steps). A candidate NAT Gateway module and
example exist for offline review, and nothing here has been tested in Azure.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.1 |
| Domain | Networking, with security, governance and management dependencies |
| Owner | Network platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08. Microsoft Learn pages read on that date, with no source check record. No design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Other cited
statements describe documented product behaviour, which has not been tested in
Azure.

## Problem

Workloads in private subnets need a deliberate, predictable and scalable way to
start connections to the internet. A private subnet is one with default outbound
access turned off. Default outbound access is the implicit internet path Azure
otherwise provides. It gives no controlled address and no capacity plan.

For virtual networks created with API versions released after 31 March 2026, new
subnets are private by default. They need an explicit outbound method
([default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)).

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable explicit outbound connectivity | NAT-SRC-001 | Authoring request, not an approved requirements record |
| Controlled and documented egress (outbound) paths | NAT-SRC-002, GR-001 | Repository guardrail |
| Encrypted transport remains an application duty | NAT-SRC-002, GR-002 | Repository guardrail |
| Cost metadata and shared charges | NAT-SRC-002, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- Outbound connections use known public IP addresses.
- You can plan and monitor source network address translation (SNAT) capacity.
  SNAT replaces a private source address and port with a public one.
- The gateway accepts no unsolicited inbound internet connections
  ([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)).

## Scope

### Applicability

Use this design where subnets need outbound internet access from stable
addresses. **Microsoft recommends** NAT Gateway for outbound connectivity and
for production workloads
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview),
[design guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design)).

NAT Gateway does not inspect or filter by destination. Where you need that, pair
it with a firewall
([secure NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/secure-nat-gateway)).
See [network security and inspection](network-security-inspection-platform.md).

A route can force-tunnel a subnet's traffic to a virtual appliance or virtual
network gateway. That traffic bypasses a NAT gateway on the same subnet
([design guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design)).
For central inspection by Azure Firewall, put the gateway on the firewall subnet
instead (see the [deployment view](#deployment-view)).

Do not use it, or assess another design first, where:

- The network is a secured Virtual WAN hub
  ([resource](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource)).
- The subnet is a gateway subnet, contains SQL Managed Instance or has Basic SKU
  resources
  ([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)).
  Basic public IP addresses were retired on 30 September 2025
  ([Basic IP guidance](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/public-ip-basic-upgrade-guidance)).
- The workload needs IP fragmentation, or connections that survive virtual
  machine (VM) live migration
  ([resource](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource)).
- The workload uses active FTP, which is not compatible. Passive FTP may fail
  with more than one public IP address
  ([troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity)).

Whether Azure blocks outbound email (SMTP) on TCP port 25 depends on the
subscription type. It is not blocked for VMs and Azure Firewall in standard
Enterprise Agreement or Microsoft Customer Agreement for enterprise (MCA-E)
subscriptions. In Enterprise Dev/Test subscriptions it is blocked by default, and
you can ask to have the block removed. For all other subscription types, Azure
blocks it for deployed VMs. Do not treat the block as an egress control
([outbound SMTP](https://learn.microsoft.com/en-us/troubleshoot/azure/virtual-network/troubleshoot-outbound-smtp-connectivity)).

You supply region, SKU, address count, demand, thresholds, targets and owners.

### Inclusions

The gateway, its public IP addresses or prefixes (contiguous address blocks),
subnet association, routing interaction, SNAT capacity, availability zones,
monitoring and operating boundaries.

### Exclusions

- Inbound publishing, see
  [regional traffic management](regional-traffic-management-platform.md).
- Firewall policy.
- Private access to Azure services, see
  [private service connectivity](private-service-connectivity-platform.md).
- Virtual network design and workload connection handling.

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Azure validation and policy-as-code controls for the candidate component | NAT-OPEN-003 | Engineering role, TBD |
| Target metrics, owners and acceptance for the requirements standard | NAT-OPEN-001 | Architecture role, TBD |
| Egress flow inventory and threat model | NAT-REQ-002, NAT-OPEN-004 | Security role, TBD |
| Alert thresholds, SNAT exhaustion triggers and runbook rehearsal | NAT-REQ-003, 005, NAT-OPEN-005 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Subnets onboarded to a gateway, and published outbound addresses. Eligible consumers TBD. | Network and consumer owners. Agreement unverified. |
| Variants and prerequisites | Gateway on a workload subnet, or on a firewall subnet. Consumers supply destinations, protocols and connection demand. | Network owner. Inputs unverified. |
| Service expectations | Availability, support hours, address change notice, capacity and recovery time objective (RTO) TBD. No commitment. | Platform owner. Agreement unverified. |
| Ownership and boundaries | The platform team operates the gateway and addresses. Consumers own application connection behaviour and destination allow-lists. | Hand-offs unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations.
Provisioning requirements are recorded in the
[NAT Gateway resource standard](../../standards/nat-gateway.md).

| Source ID | Source | Verification status |
| --- | --- | --- |
| NAT-SRC-001 | Request to author a NAT Gateway platform design | Not a versioned record. Business requirements unverified |
| NAT-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability assessed here |
| NAT-SRC-003 | Microsoft Learn pages linked in this document | Read 2026-12-08, no source check record. Behaviour not tested |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| NAT-REQ-001 | Provide explicit outbound access from known addresses (NAT-SRC-001) | Published address list matches observed source addresses | NAT-DEC-001 | Egress address test missing |
| NAT-REQ-002 | Limit egress to documented needs (NAT-SRC-002) | GR-001 flow record. Direct-egress exceptions approved | NAT-DEC-001–002 | Permitted and denied path tests missing |
| NAT-REQ-003 | Provide enough connection capacity (NAT-SRC-001) | Peak connections, destinations, throughput and headroom TBD | NAT-DEC-003 | Load test and metrics missing |
| NAT-REQ-004 | Withstand zone failure as required (NAT-SRC-001) | Availability and recovery targets TBD | NAT-DEC-004 | Failure exercise missing |
| NAT-REQ-005 | Detect failure and exhaustion (NAT-SRC-001) | Alert thresholds and response times TBD | NAT-DEC-005 | Alert test missing |
| NAT-REQ-006 | Attribute and control cost (NAT-SRC-002) | GR-003 tag values and budget TBD | NAT-DEC-003, 005 | Cost evidence missing |

## Diagrams

Both views show proposed designs. Version 0.2, 2026-12-12. Owner to confirm.

### Context and logical view

**NAT Gateway platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/nat-gateway-platform-logical.mmd).

```mermaid
flowchart TB
  subgraph vnet["Workload virtual network"]
    workload["Workload in private subnet"]
    pe["Private endpoint"]
  end
  nat["NAT Gateway"]
  internet["Internet destination"]
  service["Azure service"]
  monitor["Azure Monitor"]
  workload -->|"Outbound TCP or UDP"| nat
  nat -->|"Translated public source IP"| internet
  workload -->|"Private address"| pe
  pe -->|"Private Link"| service
  nat -->|"Platform metrics"| monitor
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
  subgraph region["Azure region"]
    subgraph spoke["Spoke virtual network"]
      workload["Workload subnet"]
    end
    subgraph hub["Hub virtual network"]
      subgraph fwsubnet["AzureFirewallSubnet"]
        firewall["Azure Firewall"]
      end
    end
    nat["NAT Gateway"]
    pip["Public IP prefix"]
  end
  internet["Internet destination"]
  workload -->|"Route over peering"| firewall
  firewall -->|"Allowed internet traffic"| nat
  pip -->|"Provides outbound addresses"| nat
  nat -->|"Translated source IP"| internet
```

Text description: spoke traffic is routed to the firewall in the hub. The NAT
gateway associated with the firewall subnet supplies the outbound addresses.
A dedicated gateway on a spoke subnet needs a recorded alternative egress
decision under [VNET-STD-006](../../standards/virtual-network.md). State
placement and Azure validation remain open (NAT-OPEN-003).

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| NAT-DEC-001 | NAT-REQ-001–002 | Make subnets private and give outbound access only to those that need it. This does not apply to delegated or managed subnets that host platform services. Configure access before changing an existing subnet, see [private subnets](#private-subnets). More explicit work per subnet. | Recommended. [Secure NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/secure-nat-gateway). | TBD |
| NAT-DEC-002 | NAT-REQ-002 | Where you require central inspection, route through the firewall and attach NAT to the firewall subnet. For direct spoke egress, record the approved alternative under VNET-STD-006 first. Central egress adds cost, latency and a shared dependency. | Recommended. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended and does not decide egress. | TBD |
| NAT-DEC-003 | NAT-REQ-003, 006 | Size addresses from measured demand (see [sizing](#capacity-and-connection-handling)) and use a public IP prefix for allow-listing. Fix connection handling before adding addresses. | Recommended. Demand unmeasured. | TBD |
| NAT-DEC-004 | NAT-REQ-004 | Prefer StandardV2 where the region and workload support it. It is the newer SKU, with known issues and no in-place upgrade from Standard. | Recommended, following Microsoft. You confirm. | TBD |
| NAT-DEC-005 | NAT-REQ-005–006 | Alert on datapath, failed connections and connection volume. Keep virtual network flow logs on ([VNET-STD-004](../../standards/virtual-network.md)). Add NAT gateway flow logs only for a stated need. | Recommended. Thresholds not agreed. | TBD |

No ADR (architecture decision record) records a NAT Gateway decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Firewall or appliance without NAT | NAT-REQ-002–003, NAT-DEC-002 | Inspection is required and its SNAT capacity is enough | One fewer resource. Capacity is that of the appliance. |
| Load balancer outbound rules | NAT-DEC-001 | An existing design already uses them | NAT Gateway takes precedence once attached. |
| Instance-level public IP | NAT-DEC-001 | Not preferred for outbound | Address and exposure managed per VM. |
| Standard, with one subnet and gateway per availability zone | NAT-REQ-004, NAT-DEC-004 | StandardV2 unavailable or unsuitable, and workloads are zonal | A subnet and gateway per zone to operate. |
| No internet egress | NAT-REQ-002 | Only private dependencies | Smallest exposure. Use private endpoints. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### SKUs and limits

From [NAT Gateway SKUs](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-sku)
and the
[resource page](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource).

| Attribute | Standard | StandardV2 |
| --- | --- | --- |
| Zones | Zonal or nonzonal. No zone redundancy | Zone-redundant |
| Bandwidth | 50 Gbps, split 25 Gbps per direction | 100 Gbps per gateway, 1 Gbps per connection |
| Packets per second | 5 million, 2.5 million each way | 10 million, 100,000 per connection |
| Public addresses | 16 IPv4 (`/28` prefix) | 16 IPv4 and 16 IPv6 (`/28`, `/124`) |
| Protocols | TCP, UDP | TCP, UDP, ICMP echo |
| Other | | IPv6, NAT64 (needs third-party DNS64), flow logs, DDoS protection (preview) |

- Both support 50,000 connections per public IP address to each destination and
  2 million connections in total. Beyond the limit new connections fail.
- Each public IP address provides 64,512 SNAT ports, shared by all attached
  subnets.
- A gateway serves one virtual network and up to 800 subnets.
- A Standard gateway cannot be upgraded to StandardV2. Replacing it needs new
  StandardV2 public IP addresses, so your outbound addresses change
  ([reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-nat-gateway)).
  Follow the [replacement order](#replace-a-standard-gateway-with-standardv2).
- StandardV2 needs StandardV2 public IP addresses. Standard public IPs and
  custom (bring your own) prefixes are not supported.
- A Standard gateway does not support a public IP address with distributed
  denial of service (DDoS) protection enabled.
- Neither SKU supports public IP addresses with the Internet routing preference.
- Microsoft lists the same gateway price for both SKUs. Compare the
  [cost of each path](#cost) before choosing one.

StandardV2 is not available in every region. Microsoft documents these known
issues ([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)):

- It disrupts IPv6 outbound connections made with load balancer outbound rules.
- Adding it may interrupt existing load balancer, firewall or instance public IP
  connections.
- Adding it together with a service endpoint to a subnet with a running VM in
  one operation might fail.

For Azure Kubernetes Service (AKS), a user-assigned StandardV2 gateway is
supported. For managed gateways, [AKS outbound types](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype)
documents StandardV2 as the default for `managedNATGateway` from API version
`2026-06-01`. Check the actual API version before relying on that default. The
[private AKS pattern](../../patterns/containers/private-aks.md) uses
user-defined routing as its baseline. NAT egress there needs review under
GR-001. The [AKS standard](../../standards/aks.md) (AKS-MS-014) covers when to
use a NAT gateway.

#### Terraform support

The [AzureRM 4.81.0 gateway resource](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/nat_gateway.html.markdown)
accepts `sku_name = "StandardV2"`. Omit `zones` for that SKU. Use a matching
[StandardV2 public IP](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/public_ip.html.markdown)
with static allocation. Both SKU changes replace the resource. Plan the
address change and update downstream allow lists before cutover.

This version exposes both settings directly. An AzAPI resource is unnecessary
for these two settings. This is a provider documentation check, not a
deployment test or a claim about the earliest compatible version.

### Topology, routing and precedence

A subnet can have only one NAT gateway, and a gateway cannot span virtual
networks. You need no route table entry. The gateway does not work until both a
public IP address and a subnet are attached
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview),
[troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity)).

Documented outbound precedence, highest first
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)):

1. User-defined route to a virtual appliance or virtual network gateway.
2. NAT gateway.
3. Instance-level public IP address on a VM.
4. Load balancer outbound rules.
5. Default system route.

A user-defined route with next hop `Internet` still uses the gateway. Load
balancers and instance public IPs still handle inbound-originated flows
([design guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design)).
Internal load balancer backends need explicit outbound access, which NAT Gateway
can provide. App Service can use it through virtual network integration
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)).
See the [App Service platform](../compute/azure-app-service-platform.md).

**Hub-and-spoke.** A hub gateway does not serve spoke subnets directly, because a
gateway cannot span networks. Spokes reach it through a hub appliance or
firewall. When the gateway is on `AzureFirewallSubnet`, the firewall needs no
extra route to use it, and spoke routes to the firewall stay. Microsoft's
guidance is to use StandardV2 with a zone-redundant firewall
([firewall integration](https://learn.microsoft.com/en-us/azure/firewall/integrate-with-nat-gateway)).
See the [hub-and-spoke platform](hub-spoke-platform.md).

### Private subnets

From
[default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access):

- The private default applies to new virtual networks created with API versions
  released after 31 March 2026. Existing virtual networks are not changed.
- Tools that specify older API versions, which can include Terraform, continue to
  set `defaultOutboundAccess` as null. Set it explicitly and check the module's
  API version.
- For an existing subnet that is not private, plan and configure explicit
  outbound connectivity **before** changing it to private.
- Existing VMs need to be stopped and deallocated after their subnet changes.
- Some services do not work on a VM in a private subnet without explicit
  outbound access, for example Windows Activation and Windows Update.
- Routes with next hop type `Internet` fail in a private subnet unless the source
  also has an explicit outbound method, such as an attached NAT gateway.
- The private setting does not apply to delegated or managed subnets that host
  platform services. Each service manages outbound access there, so check its
  documentation.
- Known issue: a load balancer backend pool configured by IP address uses default
  outbound access. Microsoft advises associating a NAT gateway with those
  backend VMs.

**Recommended:** list every route with next hop `Internet` before you change a
subnet. Do not convert that subnet until you have tested the routes in a
non-production subnet. To test, make that subnet private with the same routes and
outbound method, stop and deallocate its VM, start it, then connect to each
routed destination. Every connection must succeed from the expected source
address.

The repository
[VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
turns default outbound access off and can associate an existing NAT gateway with
a subnet.

### Network security and private access

Network security groups (NSGs) on the workload subnet or network interface still
filter outbound traffic
([troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity)).
Design rules there, not on the gateway.

**Warning:** default NSG rules allow all outbound internet traffic
([NSG overview](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview)).
A NAT gateway on a subnet whose NSG has only default rules gives unrestricted
egress. The repository's single-network example creates such an NSG, and the
GR-001 association check does not test rules.

**Recommended:** to meet NAT-REQ-002, add explicit outbound allow rules for
documented needs, then a lower-priority rule that denies the `Internet` service
tag. Or filter with a firewall.

The gateway's public address is not used for Private Link or service endpoint
traffic, or for access to a storage account in the same region. Do not rely on an
egress address allow-list for those paths.

**Microsoft recommends**
([secure NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/secure-nat-gateway)):

- Private subnets.
- Association only with subnets that need internet access.
- A public IP prefix for predictable allow-listing.
- Private Link for platform services instead of NAT.
- TLS (transport encryption) in the application, because the gateway works at
  layer 4.

[DDoS protection for StandardV2](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-nat-gateway-standardv2)
is in preview. Standard gateways are ineligible. If you use a prefix, attach
the gateway to a subnet in a virtual network with Network Protection.
The prefix inherits that protection. IP Protection requires an eligible
individual StandardV2 address. Neither option supports a custom DDoS policy.
Verify the [protection status](ddos-protection-platform.md#first-time-setup)
after any change to the addresses or subnet association.

### Identity and access

You manage NAT Gateway through the Azure management plane. No data plane identity
was found in the pages checked. **Microsoft recommends** the Network Contributor
role for management and a Delete lock on production gateways
([secure NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/secure-nat-gateway)).

Network Contributor also allows changes to other network resources, including
NSGs and routes. **Recommended:** assign it at the narrowest scope, or use a
custom role, with time-bound activation. Role scope, activation and review are
your inputs.

### Capacity and connection handling

No ramp-up or scale-out operation is needed
([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)).
Capacity grows with the number of public addresses
([design guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design)).

**Recommended** sizing method, from the limits in
[SKUs and limits](#skus-and-limits):

1. Measure peak concurrent connections to each destination address and port, and
   in total. For each destination, use virtual network flow logs or a load test.
   Before a gateway exists, you can also use your current egress device. After,
   the gateway [metrics](#monitoring) give totals only (`TotalConnectionCount`),
   with no split by destination
   ([metrics](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-metrics)).
   NAT gateway flow logs (StandardV2 only) record the destination address but not
   the port
   ([flow logs](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-flow-logs)).
2. Divide the peak for the busiest destination by 50,000 and round up. This is
   the minimum address count.
3. Add the headroom you have agreed. A prefix comes in powers of two, so round up
   to a prefix size, to at most 16 addresses.
4. Check the total peak stays under 2 million. More addresses do not raise that
   limit, so split subnets across gateways.

Flow logs may not show true concurrency, so confirm the result with a load test.
Where demand is not yet measured, you could start a non-production test with one
address. Do not take that count to production.

**Microsoft recommends**
([troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat-connectivity))
connection pooling and reuse, retries with back-off, keepalives and Private Link.
Adding SNAT ports without understanding the cause of demand should be a last
resort. Splitting subnets across gateways is another option.

The TCP idle timeout is 4 to 120 minutes, default 4. UDP is fixed at 4 minutes.
Microsoft does not recommend raising the TCP timeout above the default. Port
reuse timers are documented (65 seconds after FIN, 16 after RST, 30 half-open,
65 for UDP). Microsoft says not to depend on specific timers
([resource](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource)).

### Zones and regional resilience

From
[reliability in NAT Gateway](https://learn.microsoft.com/en-us/azure/reliability/reliability-nat-gateway):

- **Microsoft recommends** StandardV2 for automatic zone redundancy in supported
  regions. Flows in a failed zone drop and clients must retry.
- A Standard gateway with no zone is nonzonal, which Microsoft does not
  recommend. The default is no zone
  ([overview](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview)).
- You cannot change the zone choice after deployment.
- If a zonal gateway's zone fails, VMs in every zone that use it are affected.
  For zonal designs, use a subnet and gateway per zone.
- A zonal Standard gateway needs a zone-redundant or same-zone public IP.
- The service is regional. Deploy independent gateways in each region.
- The service level agreement (SLA) applies only with two or more healthy VMs and
  excludes SNAT port exhaustion. The SLA percentage was not checked.

A second region has different outbound addresses, so destination allow-lists must
include both before a failover.

### Monitoring

Metrics are `ByteCount`, `DatapathAvailability`, `PacketCount`,
`PacketDropCount`, `SNATConnectionCount` and `TotalConnectionCount`, for both
SKUs. You cannot export them through diagnostic settings, so alert on the metrics
directly ([metrics](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-metrics)).

| Signal | Microsoft's recommended alert, a starting point for you |
| --- | --- |
| Datapath availability | Below 90% over 15 minutes |
| Failed SNAT connections | `SNATConnectionCount` with `ConnectionState` = `Failed` above 0. Evaluate every minute over 5 minutes |
| Connection volume | `TotalConnectionCount` above 1,600,000, which is 80% of the limit |

[Resource Health](https://learn.microsoft.com/en-us/azure/nat-gateway/resource-health)
uses different levels. It reports Degraded when datapath availability is below
80% and above 25% over 15 minutes, and Unavailable below 25%. A gateway can
therefore raise the 90% alert while still reported healthy.

**Recommended:** record egress destinations with virtual network flow logs, as
[VNET-STD-004](../../standards/virtual-network.md) requires. Without a record you
cannot detect or investigate traffic to unapproved destinations (NAT-THR-001).
The source address in those logs is the VM's, not the gateway's
([NAT troubleshooting guide](https://learn.microsoft.com/en-us/troubleshoot/azure/nat-gateway/troubleshoot-nat)).

NAT gateway flow logs are an additional option, for StandardV2 only. The category
is `NatGatewayFlowlogsV1`, sent through diagnostic settings with a one-minute
window. Their dropped-packet fields do not include failures to establish a
connection, such as those caused by SNAT port exhaustion
([flow logs](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-flow-logs)).
They do not replace the failed connection alert.

Network Insights provides a topology view and dashboard. See the
[central monitoring pattern](../../patterns/management/central-monitoring.md) and
the [Network Watcher platform](../management/network-watcher-platform.md).

### Cost

Compare both designs with the same peak connections and monthly traffic.
Include both directions of billable traffic and check the current meters.

| Option | Include in the estimate | Choose it when |
| --- | --- | --- |
| Distributed egress | Gateways and public addresses per network or zone, processing, bandwidth and logs for each path. | Workloads need separate source addresses or failure boundaries. Allow for idle gateways. |
| Central inspection | Hub gateway and addresses, firewall capacity and processing, peering, bandwidth, logs and resilient routing. | Inspection is required and the shared path can handle the combined peak. Include the impact of a hub outage. |

An attached gateway in a peered hub does not provide transit by itself.
Trace each spoke's next hop through the inspection path before costing it.

- Microsoft lists the same gateway price for Standard and StandardV2
  ([SKU pricing guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-sku)).
  This does not establish identical total cost. Compare the number of gateways,
  addresses, processing, logging and other dependencies for the chosen topology.
- NAT gateway flow logs on StandardV2 carry an additional monthly fee, prorated
  hourly ([flow logs](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-flow-logs)). Whether log
  ingestion is billed on top was not checked.
- Count what multiplies: one gateway per region, one per zone in a zonal Standard
  design, and each public address. Central inspection adds firewall and virtual
  network peering charges to assess.
- Virtual network flow logs, their storage and any analytics also need costing.
- Hourly, data processing, public IP and bandwidth charges were not checked.
  Confirm the meters, including which are fixed per gateway or address, on the
  current price list before budgeting.

### Operational changes

- Removing a public IP address ends its active connections. Detaching a subnet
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
| StandardV2 region exclusions | The overview and SKU pages list one set of unsupported regions. Design guidance lists a different, longer set | Verify the target region. The SKU page is newer |
| ICMP | The overview lists ICMP for NAT Gateway generally. The SKU table lists it for StandardV2 only | Follow the SKU table |
| Standard zones | The SKU table says availability zones are not supported, while the same page calls Standard zonal | Read as no zone redundancy |
| Private subnet date | Some NAT pages give 31 March 2026 without the API version condition | Follow the default outbound access page |
| `Internet` routes in private subnets | The default outbound access page first says these routes break, then that they fail unless the source has an explicit outbound method. The NAT overview says they use an attached gateway ([precedence](#topology-routing-and-precedence)) | Test before converting, see [private subnets](#private-subnets) |
| Port 25 | The NAT troubleshooting page states the block without a subscription condition. The outbound SMTP page makes it depend on subscription type | Follow the SMTP page |
| `SNATConnectionCount` | The metrics page describes it both as concurrent active connections and as new connections | Test before setting capacity alerts on it |
| Not checked | SLA percentage, pricing meters, how the zone policy treats StandardV2 | Verify before use |

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| NAT gateway | Outbound translation. NAT-REQ-001, 003–004 | Subnet association | Owner TBD. Candidate component described below |
| Public IP addresses or prefix | Known source addresses. NAT-REQ-001, 003 | Consumer and destination allow-lists | Network owner. Unverified |
| Private subnets, rules and routes | Egress control. NAT-REQ-002 | [VNet pattern](../../patterns/networking/virtual-network.md) covers the network and subnets only | Network and security owners. Unverified |
| Metrics, alerts and flow logs | Detection. NAT-REQ-005 | Azure Monitor | Operations owner. Unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Region, resource groups and state | Enterprise supplies scope. Platform operates gateways | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates peered networks but exposes no NAT gateway input |
| Identity | Management roles | Identity team assigns. Platform reviews | Untested |
| Networking | Private subnets, routes, firewall and DNS | Network owner supplies. Consumers state destinations | Untested |
| Governance | Tags, policy scope, egress exceptions | Governance and security owners review | No assignment |
| Monitoring | Alerts, flow logs, incident routing | Operations supplies. Consumers report failures | Thresholds TBD |

## Security and threat model

Assets are outbound traffic, public IP addresses that third parties trust,
routing configuration and flow records. Trust boundaries are workload to internet
and operator to management plane. No formal threat model or risk acceptance
exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| NAT-THR-001: data leaves to an unapproved destination | NAT-REQ-002, GR-001 | Limited association, explicit outbound allow and deny rules, firewall where required, flow logs. Network and security owners | Denied destination tests missing | NAT alone does not filter destinations. Acceptance TBD |
| NAT-THR-002: inspection is not on the path as assumed | NAT-REQ-002, GR-001 | Review effective routes and precedence. Network owner | Route test missing | Acceptance TBD |
| NAT-THR-003: SNAT exhaustion or limit reached | NAT-REQ-003, 005 | Pooling, address sizing, alerts. Consumer and platform owners | Load test missing | Consumers share one pool of SNAT ports, so one can affect others. Acceptance TBD |
| NAT-THR-004: address change or deletion breaks access | NAT-REQ-001 | Public IP prefix, Delete lock, change control. Platform owner | Change rehearsal missing | Acceptance TBD |
| NAT-THR-005: zone or region failure removes egress | NAT-REQ-004 | SKU and per-region design. Operations owner | Failure exercise missing | Acceptance TBD |
| NAT-THR-006: traffic read or altered in transit | GR-002 | TLS in the application. Consumer owner | Transport tests missing | Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [VNet pattern](../../patterns/networking/virtual-network.md) | [Private subnets](#private-subnets) | NAT-REQ-002 | Creates no NAT gateway, public IP or routes |
| [Private AKS](../../patterns/containers/private-aks.md) | [SKUs and limits](#skus-and-limits) | NAT-REQ-001–002 | Baseline uses user-defined routing. NAT is a reviewed variant |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring) | NAT-REQ-005 | NAT alerts not mapped |
| `networking-natgateway-standard`, guidance in the [pattern catalogue](../../pattern-catalogue.md). [Candidate pattern](../../patterns/networking/natgateway-standard.md), untested | Gateway, addresses and capacity | NAT-REQ-001, 003–004, 006 | Candidate module and example exist. Azure validation and policy controls remain open |

Use the [NAT Gateway standard](../../standards/nat-gateway.md) for the selected profile.

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for NAT Gateway
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of product
documentation, not a Microsoft assessment or certification.

The
[Virtual Network service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network)
does not cover NAT Gateway as a service. It mentions considering gateways and
virtual networks across regions. It gives general network advice to use the
Standard IP SKU, limit public IP addresses and use infrastructure as code.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | NAT-REQ-003–004, NAT-DEC-004 | StandardV2, enough addresses, a gateway per region | StandardV2 known issues and region limits. Targets missing |
| Security | NAT-REQ-002, NAT-DEC-001–002 | Private subnets, limited association, outbound rules, Private Link, lock | No destination filtering without a firewall |
| Cost Optimization | NAT-REQ-006, NAT-DEC-003, 005 | Private Link where suitable. NAT gateway flow logs only when needed | Charges largely unchecked |
| Operational Excellence | NAT-REQ-005, NAT-DEC-005 | Alerts, change windows, infrastructure as code | Candidate component and runbook exist. Operations remain untested |
| Performance Efficiency | NAT-REQ-003, NAT-DEC-003 | Count of SNAT port demand, connection pooling, per-SKU limits | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check subnet compatibility, associate and publish addresses | Supply destinations, protocols and demand. Update allow-lists | [Candidate runbook](../../runbooks/nat-gateway-operations.md), untested |
| Operations | Alert, investigate exhaustion and manage capacity | Pool and retry connections. Report failures | Thresholds TBD |
| Change and transition | Schedule address and association changes. Plan SKU replacement | Test reconnection and new addresses. Update allow-lists before cutover | SKU and zone changes need a new gateway |
| Exceptions and deprecation | Record direct-egress exceptions and review dates | Accept risk through the accountable authority | None approved |
| Offboarding | Disassociate subnets. Release or retain addresses | Confirm replacement path and remove allow-list entries | Evidence TBD |

### Replace a Standard gateway with StandardV2

Follow the [migration guidance](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-v2-migrate).
Allow for downtime on both cutover and rollback. Drain active connections
and agree when to revert before changing the subnet. This sequence still
needs rehearsal.

1. Confirm the region, workload and addresses suit StandardV2, including its
   known issues. Check: no unsupported item remains.
2. Create new StandardV2 public IP addresses or a prefix, and the new gateway.
   Do not attach the subnet yet. Check: the gateway lists the new addresses.
3. Send the new addresses to consumers and destination owners, who add them
   beside the old ones. Check: each owner confirms.
4. In a maintenance window, move the subnet association to the new gateway.
   Check: run the [post-association checks](#post-association-checks).
5. Keep the old gateway and its addresses until the change is accepted.
   To roll back, confirm the original addresses are attached, restore each
   subnet association and repeat the checks.
6. Have destination owners remove the old allow-list entries. Confirm that
   no workload or rule still relies on those addresses before releasing them
   and deleting the old gateway.

### Recovery and rollback

**Recommended** actions, not rehearsed. Keep a record of each gateway's
addresses, subnets and settings.

| Failure | Action | It worked when |
| --- | --- | --- |
| Subnet association removed | Associate the recorded gateway again | The source address check passes |
| Public address removed | Attach the retained address or prefix again, supplying the full list | The gateway lists every recorded address |
| Gateway deleted | Redeploy from recorded configuration or Terraform state, attach the retained addresses, then associate subnets | The post-association checks pass |
| StandardV2 disrupts existing connections | Associate the previous Standard gateway or restore the previous outbound method | Consumers confirm connections work |

Removing a gateway from a private subnet leaves it with no internet path unless
another explicit method exists.

## Deployment and guardrails

The candidate [pattern](../../patterns/networking/natgateway-standard.md), [module](../../../infra/terraform/modules/networking/nat-gateway/README.md), [example](../../../infra/terraform/examples/nat-gateway/README.md) and [runbook](../../runbooks/nat-gateway-operations.md) exist. Their scope is described below. The
[VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
accepts the ID of an existing gateway per subnet. The
[single-network example root](../../../infra/terraform/examples/virtual-network/README.md)
cannot attach a NAT gateway. For subnets managed by the reference landing zone,
extend that root through review before use. A second state or a manual
association can conflict with the configuration that owns the subnet.

The module accepts `nat_gateway_id` but
validates subnet prefixes as IPv4 only. Its inputs cannot express a dual-stack
subnet for the IPv6 or NAT64 variants. For NAT64, enable translation on the
gateway and supply a [StandardV2 IPv4 address and DNS64](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource#nat64).

### First build steps

**Recommended** order, not tested. Try it in non-production first.

1. Confirm region, SKU, address count, subnets, destinations, tags and owners.
2. Create the public IP address or prefix with the same SKU as the gateway, then
   create the gateway and attach it. Use the Microsoft quickstart for
   [StandardV2](https://learn.microsoft.com/en-us/azure/nat-gateway/quickstart-create-nat-gateway-v2) or
   [Standard](https://learn.microsoft.com/en-us/azure/nat-gateway/quickstart-create-nat-gateway).
   Check: the gateway lists the address.
3. Create the [alerts](#monitoring) and test the action group (the alert's
   notification list). Check: the test notification arrives.
4. Apply [outbound rules](#network-security-and-private-access) on workload
   subnets. For central inspection, verify the spoke routes and firewall rules.
   The [VNet module](../../../infra/terraform/modules/networking/virtual-network/variables.tf)
   rejects an NSG on `AzureFirewallSubnet`.
5. Associate the subnet. Where the VNet module manages it, supply
   `nat_gateway_id` and do not associate it by hand. Check: the subnet shows the
   gateway.
6. Make an existing subnet private, following [private subnets](#private-subnets).
   The VNet module already turns default outbound access off.
7. Run the [post-association checks](#post-association-checks) and publish the
   addresses.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| NAT-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | [VNet controls](../../../infra/policy-as-code/VNet.md) check default outbound access is off and a security group is associated, with documented reserved-subnet exemptions | Gateway association, rules, routes and destinations unchecked. Policy owner |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None applicable to the gateway | Consumers verify application TLS |
| NAT-REQ-006, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for the gateway or public IPs. VNet tag checks cover the network only | Tag values and controls missing. Governance owner |

Relevant built-in definitions, none assigned by this repository
([networking policy reference](https://learn.microsoft.com/en-us/azure/networking/policy-reference)):
"Subnets should be private", and "[Preview]: NAT gateway should be Zone Aligned".
The latter requires exactly one zone entry. Check how it treats StandardV2 before
assigning it.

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

The current [pattern](../../patterns/networking/natgateway-standard.md), [module](../../../infra/terraform/modules/networking/nat-gateway/README.md), [example](../../../infra/terraform/examples/nat-gateway/README.md) and [runbook](../../runbooks/nat-gateway-operations.md) are scoped candidates that provision a StandardV2 gateway with a matching static IPv4 address and address association. Consumer subnet association remains external. Check regional support, route precedence and address changes before use.

Follow the pattern requirement dispositions and numbered runbook checks. Keep unperformed client, denial, telemetry, performance and recovery checks open.

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner. Open |
| Architecture approval | Egress model, threat model, SKU choice and operating responsibilities | Architecture, security and operations. Open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised egress, denial, capacity and alert tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm region, SKU, address count, demand, targets and owners.
- [ ] Recheck Microsoft sources, StandardV2 support and known issues.
- [ ] Verify effective routes, source addresses and denied destinations.
- [ ] Test every route with next hop `Internet` before making its subnet private.
- [ ] Load test connection demand and trigger each alert.
- [ ] Rehearse address changes, recovery and zone or region failure.
- [ ] Render and review the diagrams.

### Post-association checks

Test from each workload subnet, including spokes that use a hub firewall.
Open new connections for each test. Existing flows can keep their old path
or drop during migration.

| Check | How | Expected result |
| --- | --- | --- |
| Source address | Call an approved HTTPS endpoint that reports the caller's address | An address attached to the gateway. With central inspection, test from a spoke workload |
| Effective routes | View the effective routes of the VM's network interface | No route sends the test traffic to an appliance or gateway you did not intend |
| Denied destination | Attempt a new connection to an approved test target your rules deny | The expected control records the denial. DNS failure or timeout alone is inconclusive |
| Datapath | Chart `DatapathAvailability`, average | Not below your alert threshold |
| Traffic | Chart `SNATConnectionCount`, sum, split by `ConnectionState` | `Attempted` rises with your test and `Failed` stays at 0 |

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| NAT-OPEN-001 | NAT-REQ-001–006 | Agreed targets, owners and acceptance for the [NAT Gateway standard](../../standards/nat-gateway.md) missing | Architecture and repository owners | Open |
| NAT-OPEN-002 | NAT-SRC-003 | No source check record, so `sources_checked` is null. Nothing tested in Azure | Evidence verifier | Open |
| NAT-OPEN-003 | NAT-DEC-001–005 | Candidate component, example and pattern exist. No adopted ADR. Provider syntax checked. Deployment and migration untested | Engineering and architecture owners | Open |
| NAT-OPEN-004 | NAT-THR-001–006 | No egress flow inventory, threat model or risk acceptance | Security owner | Open |
| NAT-OPEN-005 | NAT-REQ-005 | No agreed thresholds or exhaustion runbook. Recovery, rollback and SKU replacement steps untested | Operations owner | Open |

## Related artefacts and sources

- Reference architectures: [hub-and-spoke](hub-spoke-platform.md),
  [network security and inspection](network-security-inspection-platform.md),
  [private service connectivity](private-service-connectivity-platform.md),
  [Azure Bastion](azure-bastion-platform.md),
  [Power Platform integration](../integration/power-platform-azure-integration-platform.md).
- Patterns: [virtual network](../../patterns/networking/virtual-network.md),
  [private AKS](../../patterns/containers/private-aks.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Standards: [virtual network](../../standards/virtual-network.md),
  [AKS](../../standards/aks.md).
- Guardrails and ADR: GR-001, GR-002, GR-003 above, and
  [ADR-0001, Recommended](../../standards/decisions/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn sources are linked beside the claims they support.
