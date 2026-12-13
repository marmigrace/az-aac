---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Hybrid connectivity platform

This design connects your own networks outside Azure to Azure virtual networks.
It uses a virtual private network (VPN), Azure ExpressRoute, or both.
ExpressRoute is a private connection to Microsoft that does not cross the public
internet. The [VPN gateway pattern](../../patterns/networking/hybrid-standard.md)
covers one Azure gateway. The end-to-end connection remains untested in Azure.

- **Use it** if you run, or ask for, a shared connection between an external
  network and Azure.
- **Decide first** which transport you need
  ([alternatives](#alternatives-and-variants)), how resilient it must be, and how
  traffic is encrypted.
- **If you already run Azure VPN or ExpressRoute gateways**, check
  [retirements and migrations](#vpn-gateway-retirements-and-migrations) now.
  Microsoft's dates have passed.
- **Next**, follow [Start here](#start-here).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Gateway example only. No live proof. |
| Version | 0.1 |
| Domain | Networking; security, management and governance dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-12. Reviewed gateway routing, encryption, backup, DNS and repository controls. |

## Business need and platform outcome

The [program](../../../COVERAGE.md) calls for a reusable hybrid connectivity
capability. This design recommends a shared platform interface between external
networks and Azure consumer networks. It is not a workload solution or a service
commitment.

The business sponsor, actual estate, requirements and accepted enterprise targets
are unverified. No live environment, deployment or testing is documented here.

## Applicability and boundaries

Use this design when both are true:

- A consumer needs an approved path between Azure and an external network.
- The provider and platform teams can operate that path.

An isolated workload without this need may not warrant a shared connection.

These are dependencies and are not designed here:

- Application protocols and external network design.
- Edge ingress and service-specific DNS.
- Point-to-site VPN (individual users' devices connecting to Azure). It is out of
  scope, so this design gives no user authentication, device or access control
  design for remote users.

Adjoining designs are [hub-and-spoke](hub-spoke-platform.md) (a central hub
network peered to workload spoke networks),
[private service connectivity and DNS](private-service-connectivity-platform.md)
and [network security and inspection](network-security-inspection-platform.md).
For Microsoft-managed hubs, see [Virtual WAN](virtual-wan-platform.md).

The design assumes:

- The network owner can reserve address space that does not overlap.
- External owners supply routes, approved flows and provider contacts.
- Your organisation provides the landing zone, identity, security and monitoring
  services.

Address overlap, an unavailable region, missing provider coverage or missing
ownership can block onboarding. The network owner must confirm each one. No real
addresses are specified here.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended: connection requests, route and flow exchange, DNS hand-off and incident escalation. Eligibility and interface versions TBD. | Network, consumer and external network owners. Agreement unverified. |
| Variants and prerequisites | Candidate VPN, provider connection or combined paths. Assess region, connectivity, address plan, encryption and route policy separately. | Network and provider owners. Supported variants unverified. |
| Service expectations | Availability, latency, throughput, support hours, recovery time objective (RTO), recovery point objective (RPO) and change notice TBD. No service level objective (SLO) agreed. | Platform and consumer owners unconfirmed. |
| Ownership and boundaries | The platform team would operate Azure-side components. External and provider teams own their segments. Consumers own workload flows and validation. | Escalation and accountability unverified. |

## Start here

The [isolated example](../../../infra/terraform/examples/hybrid-connectivity/README.md)
configures a route-based, active-active VPN gateway with dynamic route exchange disabled.
It leaves peer configuration, connections, route changes and ExpressRoute circuits to their owners.
Use the steps below to plan the wider service. A live test needs separate approval.

1. Confirm the [applicability](#applicability-and-boundaries) conditions and name
   the owners.
2. If you have existing gateways, complete the
   [migration inventory](#vpn-gateway-retirements-and-migrations).
3. Choose a transport and resilience level
   ([alternatives](#alternatives-and-variants), [resilience](#resilience-by-transport)).
4. Read [choices that are hard to reverse](#choices-that-are-hard-to-reverse).
5. Collect the inputs and build, using the steps for your transport.
6. Run the [verification checks](#verify-the-connection).

### Site-to-site VPN

Ask the external network team for:

- The VPN device model and software version, checked against Microsoft's
  [VPN device guidance](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpn-devices).
- Its public IPv4 address or fully qualified domain name.
- On-premises address ranges. They must not overlap the Azure virtual networks.
- Whether the device supports active-active gateways (two tunnels, one to each
  Azure gateway instance).
- Static routes or Border Gateway Protocol (BGP, dynamic route exchange). For
  BGP, also the peering address and autonomous system number (ASN).
- Expected throughput and number of sites.

Build in this order ([site-to-site tutorial](https://learn.microsoft.com/en-us/azure/vpn-gateway/tutorial-site-to-site-portal),
HYC-SRC-013):

1. Ask the hub owner to supply `GatewaySubnet`. Use /27 or larger.
   [HUB-STD-010](../../standards/hub-spoke-platform.md) recommends /26 or larger for growth.
2. Create the VPN gateway. This can take 45 minutes or more.
   The example stops here. Authorise the remaining steps separately.
3. Create a local network gateway. It describes the on-premises device and ranges.
4. Have the external network team configure their device. This is a manual step
   on their side. Share the key through an approved secret channel.
5. Create the connection with the same key.
6. Configure [routing and inspection](#routing-and-inspection).

### ExpressRoute

Ask the provider and external network team for:

- The provider, peering location (where you meet Microsoft's network) and
  bandwidth.
- Whether the provider offers layer 2 service (you manage routing) or managed
  layer 3 service (the provider manages routing).
- For private peering (the BGP routing path to your virtual networks), if you
  manage routing: two /30 (IPv4) or /126 (IPv6) link subnets outside virtual
  network address space, a VLAN ID and your ASN. ASNs 65515 to 65520 cannot be
  used (HYC-SRC-015).
- The on-premises prefixes you will advertise.

Build in this order:

1. Create the circuit only when the provider is ready. **Microsoft bills it from
   the moment the service key is issued** (HYC-SRC-014).
2. Give the service key to the provider. This is a manual step. Continue only when
   provider status is `Provisioned`
   ([circuit quickstart](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-circuit-portal-resource-manager)).
3. [Configure private peering](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-routing-portal-resource-manager),
   unless your provider manages routing.
4. Create `GatewaySubnet` and an ExpressRoute virtual network gateway.
5. [Link the virtual network to the circuit](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-linkvnet-portal-resource-manager).
6. Design [encryption](#encryption) and [routing and inspection](#routing-and-inspection).

For both gateways in one virtual network, follow Microsoft's
[coexistence guide](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-coexist-resource-manager)
(HYC-SRC-016). `GatewaySubnet` must be /27 or larger. The VPN gateway must be
route-based and not the Basic SKU (service tier).

### Choices that are hard to reverse

- A policy-based VPN gateway cannot be converted to route-based. You must delete
  it and create a new one (HYC-SRC-011).
- Deleting and recreating a VPN gateway changes its public IP address
  (HYC-SRC-013). The external device then needs the new address.
- Enlarging a `GatewaySubnet` smaller than /27 for coexistence means deleting the
  gateway. This causes downtime for cross-premises connections (HYC-SRC-016).
- You cannot reduce ExpressRoute circuit bandwidth. A lower bandwidth needs a new
  circuit, with disruption (HYC-SRC-014).
- You cannot change an ExpressRoute circuit from unlimited to metered data
  billing (HYC-SRC-014).
- Enabling, disabling or rotating MACsec encryption interrupts connectivity while
  keys do not match (HYC-SRC-006).

## Requirements and traceability

These are responses to the program and repository controls, not accepted
enterprise requirements. Acceptance criteria and a canonical shared
machine-readable traceability model are unverified. The repository owner is to
confirm.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| HYC-SRC-001 | [Program](../../../COVERAGE.md), hybrid topic | Repository, 2026-12-08; detailed requirements unverified. |
| HYC-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails (GR); applicability below. |
| HYC-SRC-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) | Architecture decision record (ADR), Recommended, 2026-12-07. Does not confirm any hybrid implementation. |
| HYC-SRC-004 | [VPN Gateway overview](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpngateways) | Read 2026-12-08 for encrypted VPN. |
| HYC-SRC-005 | [ExpressRoute introduction](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-introduction) | Read 2026-12-08 for private connection via provider and resiliency. Private connectivity does not establish encryption. |
| HYC-SRC-006 | [ExpressRoute encryption](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-about-encryption) | Read 2026-12-08: ExpressRoute traffic is not encrypted by default. |
| HYC-SRC-007 | [Basic public IP upgrade guidance](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/public-ip-basic-upgrade-guidance) | Read 2026-12-08 for required VPN Gateway migration. |
| HYC-SRC-008 | [VPN Gateway what's new](https://learn.microsoft.com/en-us/azure/vpn-gateway/whats-new) | Read 2026-12-08 for retirement dates. Microsoft says timelines can change. |
| HYC-SRC-009 | [VPN Gateway SKU consolidation](https://learn.microsoft.com/en-us/azure/vpn-gateway/gateway-sku-consolidation) | Read 2026-12-08. |
| HYC-SRC-010 | [ExpressRoute Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-expressroute) | Read 2026-12-08. |
| HYC-SRC-011 | [VPN Gateway configuration settings](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpn-gateway-settings) | Read 2026-12-08. |
| HYC-SRC-012 | [Azure Firewall hub-and-spoke routing](https://learn.microsoft.com/en-us/azure/firewall/firewall-multi-hub-spoke) | Checked 2026-12-12. |
| HYC-SRC-013 | [Site-to-site VPN tutorial](https://learn.microsoft.com/en-us/azure/vpn-gateway/tutorial-site-to-site-portal) | Read 2026-12-08. |
| HYC-SRC-014 | [ExpressRoute circuit quickstart](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-circuit-portal-resource-manager) | Read 2026-12-08. |
| HYC-SRC-015 | [ExpressRoute peering configuration](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-routing-portal-resource-manager) | Read 2026-12-08. |
| HYC-SRC-016 | [ExpressRoute and VPN coexistence](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-coexist-resource-manager) | Read 2026-12-08. |
| HYC-SRC-017 | [VPN as backup for ExpressRoute private peering](https://learn.microsoft.com/en-us/azure/expressroute/use-s2s-vpn-as-backup-for-expressroute-privatepeering) | Read 2026-12-08. |
| HYC-SRC-018 | [VPN over ExpressRoute private peering](https://learn.microsoft.com/en-us/azure/vpn-gateway/site-to-site-vpn-private-peering) | Checked 2026-12-12. |
| HYC-SRC-019 | [VPN Gateway FAQ](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-vpn-faq) | Checked 2026-12-12 for the BGP prefix limit and Blob Storage DNS dependency. |
| HYC-SRC-020 | [ExpressRoute routing requirements](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-routing) | Checked 2026-12-12 for prefix limits. |
| HYC-SRC-021 | [ExpressRoute advertised route limits](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-connection-manage-advertised-routes) | Checked 2026-12-12. |
| HYC-SRC-022 | [Secure your VPN Gateway deployment](https://learn.microsoft.com/en-us/azure/vpn-gateway/secure-vpn-gateway) | Read 2026-12-08 (search extract) for logging. |
| HYC-SRC-023 | [VPN gateway SKUs](https://learn.microsoft.com/en-us/azure/vpn-gateway/about-gateway-skus) | Read 2026-12-08 (search extract) for tunnel and throughput figures. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| HYC-REQ-001 | Offer a bounded hybrid interface (HYC-SRC-001, 003). | Eligibility and contract TBD. | HYC-DEC-001. The [gateway pattern](../../patterns/networking/hybrid-standard.md) needs an existing [network](../../patterns/networking/virtual-network.md). | Network owner: verify provider hand-off and connectivity. Evidence missing. |
| HYC-REQ-002 | Restrict paths to approved flows (HYC-SRC-002). | GR-001 flow approvals. Actual matrix TBD. | HYC-DEC-002; inspection companion. | Network/security: test forward, return, denied and bypass paths. Missing. |
| HYC-REQ-003 | Protect transit and operational data (HYC-SRC-002). | GR-002 approved encrypted transport and applicable data protection. Baseline and exceptions TBD. | HYC-DEC-003; endpoint and key ownership external. | Security/consumer: verify each segment and endpoint. Missing. |
| HYC-REQ-004 | Operate and recover the shared connection (HYC-SRC-001). | SLO, support and recovery criteria TBD. | HYC-DEC-004. [Gateway operations](../../runbooks/hybrid-connectivity.md) and site owner procedures. | Operations/provider: failure and restoration exercises missing. |
| HYC-REQ-005 | Manage capacity, cost and allocation (HYC-SRC-001, 002). | Traffic, headroom and budget TBD. GR-003 tags where supported. | HYC-DEC-004. Check [gateway sizing and charges](../../patterns/networking/hybrid-standard.md) with the site owner. | Network/FinOps: measure and reconcile allocation. Evidence missing. |

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and links | Owner and verification |
| --- | --- | --- | --- | --- |
| HYC-REQ-001–005, HYC-DEC-001–004 | Design 0.1 | This document; program and guardrails above. Approval record unknown. | Requirements, decisions and lifecycle tables. | Network owner to confirm. |
| ADR-0001 | 2026-12-07 | [ADR](../../standards/decisions/0001-hub-spoke-private-link-networking.md), Recommended. Does not decide hybrid transport. | HYC-DEC-001–002. | Architecture owner; acceptance missing. |
| VNet pattern and component | Pattern 0.1; working revision unknown. | [Pattern](../../patterns/networking/virtual-network.md), buildable. [Module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [root](../../../infra/terraform/examples/virtual-network/README.md) exist. | HYC-REQ-001; no gateway integration. | Repository/engineering owners record tested revision. |
| networking-hybrid-standard | Guidance 0.1 | [Hybrid connectivity standard](../../standards/hybrid-connectivity.md) and [gateway pattern](../../patterns/networking/hybrid-standard.md) | HYC-REQ-001–005. VPN gateway configuration only. | Network and site owners must verify both tunnels. |
| GR-001–003 | Guardrail files; revision unknown. | Intent is in HYC-SRC-002. [VNet control notes](../../../infra/policy-as-code/VNet.md) are partial and separate. | HYC-REQ-002–003, 005. | Policy owner to record applicable scope and evidence. |

## Platform architecture

### Topology and flows

This example shows two ways to reach the same spoke through a hub firewall.
Select the required transport. Each arrow follows an inbound request.

```mermaid
flowchart TB
  edge["On-premises network edge"]
  provider["ExpressRoute circuit"]
  subgraph hub["Hub virtual network"]
    subgraph gs["GatewaySubnet"]
      vpn["VPN gateway"]
      er["ExpressRoute gateway"]
    end
    fw["Azure Firewall"]
  end
  edge -->|"IPsec over the internet"| vpn
  edge -->|"Provider connection"| provider
  provider -->|"Private peering"| er
  vpn -->|"Spoke prefix route"| fw
  er -->|"Spoke prefix route"| fw
  fw -->|"Allowed traffic over peering"| spoke["Workload spoke"]
```

The illustrated inspection path needs explicit routes in both directions.
Without them, traffic can bypass the firewall. ExpressRoute private peering
does not encrypt traffic by default. DNS, management access, ExpressRoute
Direct and redundant links are omitted. The repository has no deployed
hybrid example.

### Routing and inspection

Design and verify routing for each environment. Do not infer it from
connectivity. Cover:

- Route advertisement (which prefixes each side announces) and propagation
  (which subnets learn them).
- Filtering, and precedence (which route wins).
- Asymmetric routing (the return path differs from the request path).
- Failure modes.

**Traffic from on-premises can bypass the firewall.** Microsoft documents these
settings for Azure Firewall in a hub-and-spoke network (HYC-SRC-012):

- Add a route table to `GatewaySubnet` with one route per spoke prefix to the
  firewall. Use the exact spoke prefixes, not a summary.
- Keep gateway route propagation on for that route table.
- On spoke route tables, turn gateway route propagation off and send `0.0.0.0/0`
  to the firewall.
- On the peerings, allow gateway transit on the hub side and use remote gateways
  on the spoke side. The spoke cannot have its
  own gateway. Check forwarded traffic on both peerings against the
  [hub standard](../../standards/hub-spoke-platform.md).

The [reference landing zone](hub-spoke-platform.md#build-order) cannot
deliver this transit path under current policy. Its plan checks reject
gateway transit, remote gateways and forwarding. Stop on those denials.

Before linking a Blob Storage private DNS zone to the VPN gateway network,
check the gateway can resolve its storage dependencies. A missing record
can disrupt the gateway. See the [DNS design](private-service-connectivity-platform.md#dns-design)
and HYC-SRC-019.

`GatewaySubnet` has limits (HYC-SRC-011):

- Network security groups (NSGs) are not supported on it, so an NSG cannot cover
  a missing route.
- A `0.0.0.0/0` user-defined route on it is not supported.
- Do not turn off BGP route propagation on it. The gateway will not function.

See also the [Virtual Network standard](../../standards/virtual-network.md). Its
VNET-STD-001 (no address overlap) and VNET-STD-006 (route spoke traffic leaving
Azure through an approved firewall or appliance unless another path is approved) apply to the hub and spokes.

### Encryption

VPN encryption and ExpressRoute provider connectivity are distinct capabilities
(HYC-SRC-004–005). **ExpressRoute traffic is not encrypted by default**
(HYC-SRC-006), so GR-002 needs an explicit encryption design on that path.

| Option | What it protects | What it adds |
| --- | --- | --- |
| IPsec (network layer encryption) over ExpressRoute private peering | The connection between your on-premises network and your Azure virtual network. | A VPN gateway and tunnel alongside ExpressRoute, with their charges. Throughput is limited by the VPN gateway and tunnel (HYC-SRC-006, 018, 023). |
| MACsec (link layer encryption) | Only the physical links between your devices and Microsoft's. It does not protect traffic through to the virtual network. | Available only on ExpressRoute Direct (your own ports into Microsoft's network), not on provider circuits. Off by default. |

For IPsec, **if you advertise the same prefixes over ExpressRoute and the VPN,
Azure uses ExpressRoute without VPN protection** (HYC-SRC-018). Set each
direction separately:

- Azure to on-premises: advertise more specific or disjoint (non-overlapping)
  prefixes on the VPN BGP session.
- On-premises to Azure: configure on-premises routing to prefer the VPN path.

For MACsec (HYC-SRC-006):

- You supply the key, store it in Azure Key Vault and decide when to rotate it.
- A key mismatch drops connectivity. Traffic does not fall back to unencrypted.
- Schedule a maintenance window. Change one link at a time after moving traffic
  to the other.

Neither option proves endpoint authorisation or end-to-end encryption.

### Keys and secrets

| Secret | Used for | Direction |
| --- | --- | --- |
| VPN pre-shared key | Site-to-site connection | Microsoft recommends at least 32 mixed characters (HYC-SRC-013). |
| VPN certificates | Optional certificate authentication, stored in Key Vault. Not on the Basic SKU, and Azure public cloud only ([about certificate authentication](https://learn.microsoft.com/en-us/azure/vpn-gateway/site-to-site-certificate-authentication-gateway-about)). | Own renewal before expiry. |
| MACsec key | ExpressRoute Direct | Key Vault, as above. |
| BGP MD5 key (optional) and ExpressRoute service key | Peering and provider provisioning | Share only with the parties who configure them. |

Recommended, following GR-002: keep these in an approved managed secret store,
restrict access, set rotation and monitor use. Never put them in code or
unprotected configuration. A key passed to Terraform can be stored in state, so
restrict and protect the state.

### VPN Gateway retirements and migrations

An AZ SKU is a gateway tier that supports availability zones. Its name ends in
`AZ`.

**Create new gateways with VpnGw1AZ to VpnGw5AZ.** You can no longer create
non-AZ VpnGw1 to VpnGw5 gateways. This applies from 1 November 2025
(HYC-SRC-009).

Microsoft's dates below have all passed (HYC-SRC-008, 009). Check current status
on those pages, then act.

| If you have | Microsoft's date | What to do |
| --- | --- | --- |
| Non-AZ VpnGw1 to VpnGw5 | Retirement September 2026. | [Upgrade to the matching AZ SKU](https://learn.microsoft.com/en-us/azure/vpn-gateway/gateway-sku-upgrade). After Microsoft's rollout, any management or configuration operation on an unmigrated gateway returns an error. The page does not date the rollout. |
| Standard or High Performance (legacy) SKUs | Retirement June 2026. | Follow [legacy SKU guidance](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-skus-legacy). |
| VpnGw1 to VpnGw5 or legacy SKU with a Basic public IP | Migration timeline moved to end of June 2026. | Migration is required (HYC-SRC-007). Use the [VPN Gateway migration tool](https://learn.microsoft.com/en-us/azure/vpn-gateway/basic-public-ip-migrate-howto). Plan up to 10 minutes of downtime. |
| Basic SKU VPN gateway with a Basic public IP | Same timeline. | **Do not use the migration tool.** [Remove the Basic public IP reference](https://learn.microsoft.com/en-us/azure/vpn-gateway/basic-sku-public-ip-remove). |
| ExpressRoute gateway with a Basic public IP | Basic public IPs retired 30 September 2025. | Use the [ExpressRoute gateway migration](https://learn.microsoft.com/en-us/azure/expressroute/gateway-migration). |
| Azure VPN Client for Linux (Preview) | Retired 31 August 2026. No longer supported. | [Move to another Linux client](https://learn.microsoft.com/en-us/azure/vpn-gateway/azure-vpn-client-linux-retirement). |

Gateways already on a Standard public IP are to be upgraded automatically to
Generation 2 around the end of March 2027, with no customer action or downtime
(HYC-SRC-009).

**Recommended:** the network owner records every gateway, its SKU, its public IP
SKU and any users of the retired Linux client (HYC-OPEN-005). To read a gateway's
SKU:

```azurecli
az network vnet-gateway show --name "vpn-gateway" --resource-group "test-rg" --query "sku.name"
```

Confirm migration status and impact before any change.

### Resilience by transport

Your organisation sets the availability and recovery targets. Then choose.

| Transport | Decide | Microsoft guidance |
| --- | --- | --- |
| ExpressRoute site level | One circuit or two. | For maximum resiliency, Microsoft recommends two circuits in two peering locations. A single circuit (standard resiliency) is for non-production and non-critical workloads and does not protect against loss of the location (HYC-SRC-005, 014). A middle level, high resiliency, uses ExpressRoute Metro (HYC-SRC-010). |
| ExpressRoute paths and gateway | Both circuit connections, devices, providers, gateway zones. | Run both connections active-active, use Bidirectional Forwarding Detection (BFD) for faster failover, use a different provider per circuit and a zone-redundant gateway (HYC-SRC-010). |
| VPN | Gateway mode, SKU, on-premises devices. | Active-active mode with AZ SKUs is recommended. The device needs a tunnel to each gateway instance. Use active-standby if the device cannot do this (HYC-SRC-013). |
| VPN as ExpressRoute backup | Whether a backup path is enough. | Private peering only. There is no VPN failover for Microsoft peering (HYC-SRC-016). ExpressRoute is the primary path and the VPN is the standby path. Not recommended for latency-sensitive, mission-critical or bandwidth-intensive workloads (HYC-SRC-017). |

With a VPN backup, Azure prefers ExpressRoute for the same prefix, but the
longest prefix match still applies. Set on-premises devices to prefer
ExpressRoute too, or traffic becomes asymmetric (HYC-SRC-016). Maintain and test
the passive path (HYC-SRC-017).

**Keep the backup independent.** With Microsoft peering, the on-premises
router can learn the VPN gateway's public address over ExpressRoute. Route
the backup tunnel over the internet (HYC-SRC-016). An encrypted tunnel over
the same circuit cannot survive loss of that circuit. During failover, check
both directions and confirm the backup carries the required workload volume.

### Limits to check and alert on

| Limit | Value and effect | Source |
| --- | --- | --- |
| Prefixes you advertise over ExpressRoute private peering | 4,000 IPv4 (10,000 with the Premium add-on) and 100 IPv6. The BGP session drops if exceeded. | HYC-SRC-020 |
| Prefixes over Microsoft peering | 200 per BGP session. | HYC-SRC-020 |
| Prefixes Azure advertises to on-premises on one ExpressRoute connection | 1,000 IPv4 and 100 IPv6. The connection disconnects if exceeded, including for spokes using gateway transit. | HYC-SRC-021 |
| Prefixes advertised to a VPN gateway | 4,000. The BGP session drops if exceeded. | HYC-SRC-019 |
| VPN tunnels and aggregate throughput benchmark | VpnGw1AZ to 3AZ: 30 tunnels. VpnGw4AZ and 5AZ: 100. Benchmarks range from 650 Mbps to 10 Gbps by SKU and generation. | HYC-SRC-023 |
| Circuit bandwidth and gateway throughput | Depends on the choice. All virtual networks on a circuit share its bandwidth. | HYC-SRC-010 |

### Components, standards and interfaces

Use the [hybrid connectivity standard](../../standards/hybrid-connectivity.md)
for VPN and ExpressRoute decisions. The
[Virtual Network standard](../../standards/virtual-network.md) and the
all-resources guardrails apply.

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| VPN gateway or provider connection | Candidate hybrid transport; HYC-REQ-001, 004–005. | Provider hand-off, selected gateway and regional/SKU support. VPN configuration and compatibility need verification. | Network/provider owners; HYC-SRC-004–005, design unverified. |
| Hub, routes and inspection | Controlled path to consumers; HYC-REQ-001–002. | Approved flows, route exchange and return paths; [hub design](hub-spoke-platform.md) and [inspection design](network-security-inspection-platform.md). | Network/security owners; no path evidence. |
| Encryption and identity | Protect traffic and management; HYC-REQ-003. | Approved encrypted transport, [keys and secrets](#keys-and-secrets), scoped access. Workload endpoints remain consumer-owned. | Security/identity/consumer owners; GR-002, settings unverified. |
| DNS, telemetry and tags | Resolution, operation and cost attribution; HYC-REQ-001, 004–005. | [DNS design](private-service-connectivity-platform.md), incident destination and GR-003 values. | DNS/operations/governance owners; integration unverified. |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement, region, quotas and protected state. | Enterprise supplies scope; network team owns shared components. | [Landing zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) creates networks and peerings. Supply hybrid gateways and circuits separately. |
| Identity | Management and emergency access. | Identity team grants scoped access; platform reviews; consumers own workload identity. | Role and access reviews missing. |
| Networking | Provider hand-off, address inventory, routes, DNS and inspection. | Network/provider teams supply paths; consumers approve flows. | Route, DNS, overlap and provider checks missing. |
| Governance | GR-001–003, policy scope and exceptions. | Security/governance review; consumer supplies impact and authorisation. | Coverage and assignment unverified. |
| Monitoring | [Logs and alerts](#logs-and-alerts) for connection, routing, capacity and changes. | Operations supplies collection and escalation; provider and consumer supply contacts. | Retention, alerts and support agreement missing. |

### Logs and alerts

- **VPN:** send `GatewayDiagnosticLog`, `TunnelDiagnosticLog`,
  `RouteDiagnosticLog` and `IKEDiagnosticLog` to an approved destination. Alert on
  connection failures, tunnel state and BGP peer status (HYC-SRC-022).
- **ExpressRoute:** alert on circuit, peering and gateway metrics. Configure
  Service Health maintenance notices and Connection Monitor (HYC-SRC-010).
- **Changes:** archive the activity log and alert on gateway, connection and
  circuit changes. Microsoft says activity log data is kept for only 90 days
  unless you export it (HYC-SRC-010).
- **Routes:** review advertised and learned prefixes against the approved list and
  the [limits](#limits-to-check-and-alert-on). This helps detect a route leak.

### Verify the connection

Run these after building, and keep the output as evidence.

| Check | How | Expected result |
| --- | --- | --- |
| VPN connection | `az network vpn-connection show --name <connection-name> --resource-group <resource-group-name>` | `provisioningState` is `Succeeded` and `connectionStatus` is `Connected`. |
| ExpressRoute circuit | `az network express-route show --resource-group <resource-group-name> --name <circuit-name>` | `serviceProviderProvisioningState` is `Provisioned` and `circuitProvisioningState` is `Enabled`. |
| Learned routes (BGP) | `az network vnet-gateway list-learned-routes --resource-group <resource-group> --name <gateway-name> --output table` | Only the approved on-premises prefixes, plus Azure's own. |
| Spoke routes and inspection | Check effective routes on a spoke network interface, and the firewall logs. | Next hops match the design in both directions. |
| Allowed and denied flows | Test from agreed points on each side. | Approved flows work. Denied and bypass attempts fail. |
| Encryption | Check tunnel or MACsec state and which path carries the traffic. | No protected flow uses an unencrypted path. |
| Failover | In a maintenance window, disable the primary path. It can disrupt service. | Traffic moves to the backup within the target, then returns. |

## Technical design and decisions

All decisions are recommended, with accountable decision-makers unconfirmed.
Review consequential transport, routing and encryption choices for a future ADR.
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is
Recommended, not an accepted hybrid decision.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| HYC-DEC-001 | HYC-REQ-001, 004–005 | Select VPN or provider connection against requirements rather than mandate one. Shared transport reduces duplication but couples consumers. | Recommended; HYC-SRC-004–005; capacity and availability unverified. | Network/architecture. |
| HYC-DEC-002 | HYC-REQ-001–002 | Explicit route and flow policy, including return and alternate paths. Control increases coordination and complexity. | Recommended; GR-001. | Network/security. |
| HYC-DEC-003 | HYC-REQ-003 | Verify encryption separately on every relevant segment and endpoint. Private provider connectivity alone is not encryption. Additional encryption adds key management and possible overhead. | Recommended; GR-002, HYC-SRC-004–006. | Security/consumer. |
| HYC-DEC-004 | HYC-REQ-004–005 | Assess independent failure domains, provider support, capacity and shared charges before choosing redundancy. See [resilience](#resilience-by-transport). | Recommended; targets and evidence missing. | Operations/network/FinOps. |

These topology decisions are open:

| Open decision | Question | Owner |
| --- | --- | --- |
| Gateway placement | Hub `GatewaySubnet` with spoke gateway transit, or another layout? The Basic VPN gateway cannot be shared with peered networks. | Network |
| Self-managed hub or Virtual WAN | See [Virtual WAN](virtual-wan-platform.md). | Network/architecture |
| Routing method | BGP or static routes? | Network/provider |
| Inspection | Is hybrid traffic forced through inspection in both directions? | Network/security |
| ExpressRoute design | Private or Microsoft peering, provider circuit or ExpressRoute Direct, circuit SKU (Local, Standard or Premium) and gateway SKU? | Network |

Exceptions need scope, risk, compensating controls, accountable approver, review
or expiry and evidence. None is approved here.

### Alternatives and variants

Answer these first:

1. What bandwidth and latency do consumers need?
2. May this traffic cross the public internet?
3. What outage can consumers accept?
4. Is a provider available at a suitable location, and how long will it take?
5. What can you spend on fixed and per-gigabyte charges?

| Criterion | Site-to-site VPN | ExpressRoute |
| --- | --- | --- |
| Path | Encrypted tunnel over the public internet. | Private connection, not over the public internet. Not encrypted by default. |
| Bandwidth | Up to the gateway SKU benchmark (see [limits](#limits-to-check-and-alert-on)). A single tunnel can be much slower than the aggregate benchmark. | Provider circuits from 50 Mbps to 10 Gbps. ExpressRoute Direct offers 10, 100 or 400 Gbps ports (HYC-SRC-005). |
| Latency and reliability | Depends on the internet path. | Microsoft describes more reliability and consistent latency than typical internet connections (HYC-SRC-005). |
| Lead time | No circuit provider. Needs your device team. | Needs provider provisioning. Duration unverified. |

**Default starting point (this repository's recommendation, not a Microsoft
requirement):** start with site-to-site VPN if the answers allow an internet path
and the VPN limits. Choose ExpressRoute if they do not.

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Encrypted VPN | HYC-REQ-001, 003; HYC-DEC-001, 003 | Internet path is acceptable and needs fit the gateway limits. | Key lifecycle and path capacity need verification; HYC-SRC-004. |
| ExpressRoute provider connection | HYC-REQ-001, 003–005; HYC-DEC-001, 003–004 | A private path, higher bandwidth or consistent latency is needed, and a provider covers you. | Provider dependency and cost. Not encrypted by default, so design and verify [encryption](#encryption) separately (IPsec over private peering; MACsec on ExpressRoute Direct only); HYC-SRC-005–006. |
| Combined paths | HYC-REQ-004–005; HYC-DEC-004 | Recovery needs justify additional paths, or some sites are not on ExpressRoute. | Added cost and route/failover complexity. Independence and failover behaviour unverified for your environment. |
| Virtual WAN | HYC-REQ-001, 005; HYC-DEC-001 | Many branches or regions. See [Virtual WAN](virtual-wan-platform.md). | Microsoft-managed hubs. Different design and cost. |
| No shared hybrid path | HYC-REQ-001; HYC-DEC-001 | No approved external connectivity need. | Avoids shared dependency. Consumers cannot assume hybrid access. |

## Security and threat model

Assets include traffic, routes, credentials, connection configuration and
telemetry. Boundaries include external network/provider, Azure hub/consumer,
management and resolver paths. No formal threat model or risk acceptance was
identified. The security owner is to lead one.

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| HYC-THR-001: route leak or bypass exposes a consumer | HYC-REQ-002; [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Network/security review route exchange, segmentation and [inspection coverage](#routing-and-inspection). Alert on route changes. | Allowed, denied, alternate and return path tests missing, including gateway-side bypass. | External network risk; owner and acceptance unverified. |
| HYC-THR-002: traffic disclosure or compromised management | HYC-REQ-003; [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Security/identity owners verify encrypted segments, scoped access and [key lifecycle](#keys-and-secrets). Alert on configuration changes. | Protocol, access and rotation tests missing. | Endpoint and provider risk; acceptance unverified. |
| HYC-THR-003: provider or shared gateway failure | HYC-REQ-004–005 | Network/operations map dependencies and recovery. | Provider failover and restoration exercises missing. | Common failure risk; owner and acceptance unverified. |

## Pattern selection

Choose `networking-hybrid-standard` in the [pattern catalogue](../../pattern-catalogue.md)
for the Azure side of a single-site VPN. Check provider and peer dependencies separately.

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| HYC-REQ-001–003 | [VNet pattern](../../patterns/networking/virtual-network.md), buildable. | One VNet and its listed subnets only; no hybrid path. | Reserve addresses and separately design gateways, routes and rules. |
| HYC-REQ-001, 004–005 | [Active-active gateway](../../patterns/networking/hybrid-standard.md), offline guidance. | Platform owns the Azure gateway. The site team owns the remote peer. | Check capacity, cost and failure of each tunnel. A second transport or carrier circuit needs a separate design. |

## Well-Architected Framework and evidence

This is a platform design lens against the Azure Well-Architected Framework (WAF),
not certification. Sources support only the claims recorded above.
Recommendations are local unless marked as Microsoft's.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | HYC-REQ-004, HYC-DEC-004. | Redundancy adds cost. Independent failure domains and recovery unverified. | HYC-SRC-005, 010, 017. Specific failover behaviour unverified. |
| Security | HYC-REQ-002–003, HYC-DEC-002–003; GR-001/002. | Encryption and inspection increase operational burden. Test all segments. | HYC-SRC-004–006, 010, 022. |
| Cost Optimization | HYC-REQ-005, HYC-DEC-004; GR-003. | See cost drivers below. Pricing unknown. | HYC-SRC-010. |
| Operational Excellence | HYC-REQ-004, HYC-DEC-004. | Multi-party escalation, change and runbooks not agreed. | HYC-SRC-010. |
| Performance Efficiency | HYC-REQ-005, HYC-DEC-001. | Encryption and inspection may add latency. Measure representative traffic. | [Limits](#limits-to-check-and-alert-on). Region support unverified. |

Cost drivers, without prices:

| Fixed | Variable |
| --- | --- |
| Gateway hours by SKU (VPN, ExpressRoute) and public IPs. | Outbound data on metered ExpressRoute circuits. Inbound is free, except with Global Reach (site-to-site linking over ExpressRoute) (HYC-SRC-010). |
| Circuit monthly fee, or ExpressRoute Direct port fee, plus any Premium fee. | Scale units on scalable ExpressRoute gateways. |
| Provider charge. Unlimited data plan fee. | VPN egress data. |
| Duplicate circuits, gateways or devices for resilience. | Log ingestion and retention. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review address, flow, route, encryption and capacity requests. | External/provider and consumer owners supply contacts, approved needs and representative test points. | Agree the service contract. Check [gateway prerequisites](../../runbooks/hybrid-connectivity.md#prerequisites) and record the peer handover. |
| Operations | Monitor connection, routes and capacity; coordinate incidents and recovery. | Provider handles its segment; consumers validate workload recovery. | Alerts, support hours and exercises missing. |
| Change and transition | Assess affected routes, versions, interfaces and controls; stage changes and set rollback triggers. | Provider and consumers test and approve dependencies. | Migration and rollback feasibility unverified. Stop and escalate if unsafe. |
| Exceptions and deprecation | Track approval, expiry, notice and dependency inventory. | Risk owner accepts exceptions; consumers migrate. | Approval, notice and support period missing. |
| Offboarding | Remove authorised routes, access and connection; handle records and state under retention rules. Delete unused circuits after the provider deprovisions them. Deleting the circuit stops its billing. | Consumer/provider confirm dependencies removed. | Disposal and handover evidence missing. |

## Deployment and guardrails

| Requirement ID | Pattern and component | Deployment root | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| HYC-REQ-001, 005 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md), network dependency only. | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md). | Existing resource group, approved address allocation and tags; Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root; tested revision unknown. | The [VNet run](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) included no hybrid gateway. |
| HYC-REQ-001–005 | [VPN gateway module](../../../infra/terraform/modules/networking/hybrid-connectivity/README.md) | [Gateway example](../../../infra/terraform/examples/hybrid-connectivity/README.md) | Terraform `>= 1.11, < 2.0`, AzureRM 4.81.0. Supply a dedicated group, region, name, tags, gateway subnet and two static Standard public IPs. | [Mock tests](../../../infra/terraform/modules/networking/hybrid-connectivity/tests/baseline.tftest.hcl) cover the gateway plan. Network and site owners must verify connectivity, monitoring and recovery. |

The [landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
creates networks and peerings. It does not attach the gateway.
Do not apply the [spoke route tables](../../../infra/terraform/modules/networking/route-table/README.md)
to `GatewaySubnet`. They disable route propagation.
Agree state ownership, locking, backup and recovery before any authorised deployment.

Cross-domain composition belongs only in the reference landing zone. Modules
remain flat without sibling calls. Avoid local-state fallback or duplicate
resource ownership. Coordinate implementation with the repository owner.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| HYC-REQ-002, GR-001: controlled paths | No hybrid flow check identified. | No hybrid flow rule/test identified. | Applicable definition and assignment unverified. | Manual path verification needed; network/policy owners. |
| HYC-REQ-003, GR-002: encryption | No hybrid transport check identified. | No hybrid transport rule/test identified. | Applicable definition and assignment unverified. | Verify actual segments and endpoints; security/policy owners. |
| HYC-REQ-005, GR-003: tags | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py), [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [Rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment unverified. | VNet-only partial checks; [notes](../../../infra/policy-as-code/VNet.md); gateway/provider coverage missing. Policy/governance owners. |

The [offline checks](../../../docs/architecture/connectivity-desktop-ai/validation.md)
cover candidate configuration. Verify live policy assignments and enforcement separately.
Record commands, results, dates and revisions for each path test.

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

## Promotion gates and acceptance

Gates and decision rights are recommended, subject to repository owner agreement.
Independent reviews are separate. No acceptance is recorded.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, source, requirements, contract and open risks ready for review? | Network architect and repository owner; unverified. |
| Architecture approval | Threat model, alternatives, exceptions and ownership reviewed independently? | Architecture, security, engineering and operations reviewers; each acceptance missing. |
| Deployable | Component, root, tests, lifecycle controls and runbooks evidenced at a named revision? | Engineering, security and operations reviewers; each acceptance missing. |
| Environment verification | Separately authorised checks of provider, paths, encryption and operations in the intended environment. | Environment owner and operators; authorisation and evidence missing. Not a prerequisite for general architecture approval. |

## Validation checklist

- [ ] Confirm requirements, owners, service contract, targets and source of truth.
- [ ] Review paths, encryption, threat model, exceptions and all five pillars.
- [ ] Verify implementation, controls, versioned tests and operational lifecycle.
- [ ] Run the [connection checks](#verify-the-connection) and keep the results.
- [ ] Obtain separate reviewer decisions and any environment authorisation.

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| HYC-OPEN-001 | HYC-REQ-001, 004–005 | Contract, provider, region, targets and accountable owners unknown. | Network/repository owners | Agree requirements and decision rights; dated agreement missing. | Open |
| HYC-OPEN-002 | HYC-DEC-002–003, GR-001–002 | Routes, encryption boundaries, threat model and residual risk unverified. | Network/security owners | Review each path; verify uncertain product behaviour against primary sources and retain assessment. | Open |
| HYC-OPEN-003 | HYC-REQ-001–005, GR-001–003 | Validate the VPN gateway against the hybrid standard. Peer integration, carrier scope, guardrails and live tests remain open. | Engineering/policy owners via repository owner | Define contracts and record versioned results and coverage. | Open |
| HYC-OPEN-004 | HYC-DEC-004 | Operations, recovery, cost allocation and independent reviews missing. | Operations/FinOps/architecture owners | Agree runbooks, evidence and promotion gates. | Open |
| HYC-OPEN-005 | HYC-REQ-004 | Existing gateways, public IPs and Linux clients may be past [migration dates](#vpn-gateway-retirements-and-migrations). | Network owner | Dated inventory and migration record. | Open |

## Related artefacts and sources

- [Networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md),
  [networking patterns](../../patterns/networking/README.md) and the
  [ADR catalogue](../../standards/decisions/README.md).
- [Gateway runbook](../../runbooks/hybrid-connectivity.md) and
  [test handover](../../../docs/architecture/connectivity-desktop-ai/claude-handover.md#hybrid-connectivity).
  Provider arrangements need separate guidance.
- [Older workload design](hub-spoke-landing-zone.md) is not this platform design.
  Related platform designs are linked under boundaries.
- Microsoft Learn: HYC-SRC-004–023 above. [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
  are linked for context. The source table records the checks. No live
  environment tests are recorded for this design.
