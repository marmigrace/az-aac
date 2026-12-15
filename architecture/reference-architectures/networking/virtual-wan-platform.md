---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Virtual WAN networking platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Plain-hub Terraform candidate exists. Transit controls and Azure verification remain incomplete |
| Version | 0.1 |
| Domain | Networking; security, identity, governance and management dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-12. Checked hub connections, routing intent, failover paths and VPN diagnostics. |

## Business need and platform outcome

This is a design for a shared Azure Virtual WAN platform. Microsoft manages the
hub network. Your platform team manages connections, routing and security.

It is for you if you have many branches, several Azure regions or remote users,
and running your own hubs, peerings and transit routes takes significant effort.
It is guidance only. A candidate plain-hub module and example exist for offline
review, and nothing here has been tested in Azure.

1. Check [whether it applies](#applicability-and-boundaries).
2. Decide the tier, regions, hub address ranges, routing model and encryption
   exceptions. See [decisions](#technical-design-and-decisions).
3. Follow the [build order](#build-order-and-checks). Some choices cannot be
   undone.

Sponsor, targets and acceptance are inputs from the adopting organisation.
Microsoft describes Virtual WAN as bringing networking, security and routing
functions together in a single operational interface ([V-ABOUT]).

## Applicability and boundaries

Work down this table and stop at the first row that matches.

| Order | Your situation | Choose |
| --- | --- | --- |
| 1 | Workloads, hybrid links or remote users need IPv6. Advertising IPv6 prefixes from on-premises breaks IPv4 connectivity for Azure resources ([V-FAQ]). | [Self-managed hub-spoke](hub-spoke-platform.md). Microsoft says so ([V-ARCH]). |
| 2 | You need NAT Gateway in the hub. It is not supported there ([V-ARCH]). | Not this design. |
| 3 | You need Azure DDoS Network or IP Protection on hub public IP addresses. Hub public IP addresses do not support DDoS Protection ([V-WAF]). See the [DDoS Protection platform](ddos-protection-platform.md). | Not this design. |
| 4 | You need full control and granularity of routing ([V-CAF]). | Self-managed hub-spoke. |
| 5 | You need multi-region global connectivity, SD-WAN, more than 30 branch sites, or transit between VPN and ExpressRoute ([V-CAF]). | Virtual WAN. |
| 6 | You need no full mesh, or have fewer than 30 IPsec site-to-site tunnels per region ([V-CAF]). | Self-managed hub-spoke. |

Microsoft gives the criteria in rows 4 to 6 ([V-CAF]). The order is this
repository's design recommendation, not a Microsoft rule. It settles cases that
match both, such as several regions with fewer than 30 tunnels in each.

This design excludes:

- workload networks inside spokes
- application ingress design
- private endpoint and DNS design (see the
  [private connectivity platform](private-service-connectivity-platform.md))
- the choice of firewall or network virtual appliance (NVA).

Regions, hub count, address ranges, throughput, availability targets, firewall
or NVA product, and routing model are adopter inputs. None is chosen here.

### Terms used here

| Term | Meaning |
| --- | --- |
| Hub, spoke | A hub is a Microsoft-managed virtual network. A spoke is your virtual network connected to it. |
| Secured hub | A hub with security and routing policies, such as one with Azure Firewall ([V-SHUB]). |
| Plain hub | A hub without a firewall or NVA. |
| Routing intent | Hub routing policies that send private or internet traffic to a firewall, NVA or security service in the hub ([V-RI]). |
| BGP | Border Gateway Protocol, which exchanges routes between networks. |
| IPsec | Encryption for VPN tunnels. |
| SD-WAN | Software-defined wide area network, usually a vendor product that connects branches. |
| NSG | Network security group, which allows or denies traffic in a virtual network. |
| DNAT, SNAT | Destination or source network address translation: rewriting where traffic goes to or comes from. |
| Asymmetric routing | Replies return by a different path. A firewall on one path can then drop them. |
| Route map | A Virtual WAN rule that filters or changes routes. |
| Scale unit | The unit of gateway capacity you choose. |
| Routing infrastructure unit | The unit of hub router capacity. |
| Virtual hub extension pattern | Putting a shared service in its own spoke, because you cannot put it in the hub. |
| ADR | Architecture decision record. |
| RTO, RPO | Recovery time objective and recovery point objective. |

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended, each by request: spoke virtual network connections, branch site-to-site VPN, ExpressRoute, user VPN and firewall rule changes. Eligible consumers TBD. | Network and consumer owners. Agreement unverified. |
| Variants and prerequisites | Standard Virtual WAN with plain or secured hubs. Non-overlapping addresses, regions, identity and flow matrix required. | Network owner. Inputs unverified. |
| Service expectations | Availability, support hours, throughput, latency, RTO, RPO and change notice TBD. | Platform owner. No commitment. |
| Ownership and boundaries | Platform operates the virtual WAN, hubs, gateways and routing. Consumers own spokes and workload controls. Enterprise teams supply identity, governance and telemetry. | Escalation path unverified. |
| Shared firewall or NVA policy | Recommended: network and security owners own the policy. Consumers request rules with source, destination, port, reason and expiry. Security reviews each request. | Appointment and request path unverified. |

## Requirements and traceability

These are design-scoped responses to the request and existing guardrails, not
approved enterprise requirements. Use the [Virtual WAN standard](../../standards/virtual-wan.md). Spokes follow the
[virtual network standard](../../standards/virtual-network.md).

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| VWAN-SRC-001 | Request for a reusable Virtual WAN platform design | Business requirements unverified. |
| VWAN-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability assessed here. |
| VWAN-SRC-003 | Microsoft Learn pages listed under [sources](#related-artefacts-and-sources) | Checked 2026-12-08. Not tested in Azure. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| VWAN-REQ-001 | Offer shared any-to-any connectivity through a defined interface (VWAN-SRC-001). | Consumer contract and topology approval TBD. | VWAN-DEC-001. | Onboarding and reachability tests. None yet. |
| VWAN-REQ-002 | Limit ingress, egress and inter-segment paths to documented needs (VWAN-SRC-002). | GR-001 flow matrix. Permitted and denied paths. | VWAN-DEC-002. | Path tests in both directions, including bypass. None yet. |
| VWAN-REQ-003 | Protect transport and management access, and tag shared resources (VWAN-SRC-002). | GR-002 approved transport. GR-003 tag keys. | VWAN-DEC-003. | Encryption, access and tag evidence missing. |
| VWAN-REQ-004 | Survive the failures the adopter names (VWAN-SRC-001). | Availability, RTO and RPO TBD. | VWAN-DEC-004. | Failover exercises missing. |
| VWAN-REQ-005 | Manage limits, capacity and cost (VWAN-SRC-001). | Traffic, headroom and budget TBD. | VWAN-DEC-005. | Load and cost measurements missing. |

## Platform architecture

### Topology and flows

This [logical view](../../diagrams/virtual-wan-platform-logical.mmd) follows a
branch request to a local or remote spoke. Both secured hubs apply private
traffic routing policies ([V-RI]). Arrows follow the request from the branch.

```mermaid
%% Virtual WAN, logical view. Guidance 0.1, 2026-12-12. Network owner.
%% Related: ../reference-architectures/networking/virtual-wan-platform.md
flowchart TB
  site["Branch"]
  subgraph wan["Standard Virtual WAN"]
    subgraph ra["Secured hub A"]
      vpn["Site-to-site VPN gateway"]
      fa["Azure Firewall A"]
    end
    subgraph rb["Secured hub B"]
      fb["Azure Firewall B"]
    end
  end
  site -->|"IPsec tunnel"| vpn
  vpn -->|"Private traffic policy"| fa
  fa -->|"Hub connection"| sa["Workload spoke A"]
  fa -->|"Inter-hub transit"| fb
  fb -->|"Hub connection"| sb["Workload spoke B"]
```

The remote path crosses both firewalls. Verify their rules, the return path
and the effective routes. A plain hub provides no equivalent inspection.
The single branch tunnel illustrates routing only. Recovery needs a second
connection and a tested failover path.

The [deployment view](../../diagrams/virtual-wan-platform-deployment.mmd)
separates platform resources from consumer networks. Arrows show resource
relationships and diagnostic destinations.

```mermaid
%% Virtual WAN, deployment view. Guidance 0.1, 2026-12-12. Network owner.
%% Related: ../reference-architectures/networking/virtual-wan-platform.md
flowchart TB
  subgraph platform["Connectivity subscription"]
    wan["Standard Virtual WAN"]
    a["Secured hub A · Region A"]
    b["Secured hub B · Region B"]
    wan -->|"Contains"| a
    wan -->|"Contains"| b
  end
  a -->|"Hub connection"| sa["Spoke A in consumer subscription A"]
  a -->|"VPN and firewall logs"| logs["Log Analytics workspace"]
  b -->|"Firewall logs"| logs
  b -->|"Hub connection"| sb["Spoke B in consumer subscription B"]
```

Each spoke has one hub connection. Configure diagnostic settings on the
gateway and firewalls and confirm their logs arrive ([V-REF], [V-FWLOG]).
Both views describe a proposed design.

Behaviour:

- A hub is a Microsoft-managed virtual network. A region can have several hubs
  ([V-ABOUT]).
- All hubs in a Standard virtual WAN are connected in a full mesh. Hubs in
  different virtual WANs do not communicate ([V-ABOUT]).
- One virtual network can connect to only one virtual hub ([V-ABOUT]).
- Transit between VPN and ExpressRoute needs the branch-to-branch setting
  enabled and BGP ([V-ABOUT]).
- By default, `0.0.0.0/0` propagation is disabled on site and ExpressRoute
  connections and enabled on virtual network connections. A default route does
  not propagate between hubs ([V-FAQ]).

**A plain hub is not segmented.** By default, connections use the default route
table, so spokes and branches can all reach each other ([V-ANY]). A hub without
a firewall or custom route tables applies no filtering between them. Before you
onboard a spoke to such a hub, require one of these:

- spoke NSGs and an approved GR-001 flow matrix
- route isolation with custom route tables.

#### Shared services and Bastion

- Shared services such as DNS and Bastion go in a spoke, using the virtual hub
  extension pattern ([V-ARCH]).
- To reach virtual machines in other virtual networks through the hub, use the
  Bastion IP-based connection feature ([V-BAS]). It needs the Standard SKU or
  higher and the setting turned on. Basic and Developer do not support it
  ([V-BASIP]).
- With a secured hub, `AzureBastionSubnet` must be in a virtual network whose
  hub connection has `0.0.0.0/0` propagation disabled ([V-BAS]). Propagation is
  on by default for virtual network connections, so turn it off.
- Design recommendation: give Bastion its own spoke. The setting applies to the
  whole virtual network connection. In a shared spoke, DNS and every other
  service would also lose the default route to the hub firewall.

#### Internet ingress spokes

An internet routing policy advertises `0.0.0.0/0` to every connection that has
default route propagation on ([V-RI]). This can make replies from a public
ingress resource asymmetric. Some ingress services do not accept the route.

- Application Gateway v2 does not support redirecting `0.0.0.0/0` through a
  virtual appliance or hub ([V-AGW]). A private deployment has different route
  rules ([V-AGWP]).
- Design inference from [V-RI] and [V-AGW]: for a standard Application Gateway v2
  spoke, disable `0.0.0.0/0` propagation on its hub connection, or use a private
  deployment. This combination is not tested.
- Disabling propagation means that spoke's internet egress is no longer
  inspected by the hub firewall. Record this as a GR-001 direct-egress
  exception.
- For each other ingress service, check its routing rules, choose a setting and
  test the return path.

### Compared with self-managed hub-spoke

| Concern | Virtual WAN | [Self-managed hub-spoke](hub-spoke-platform.md) |
| --- | --- | --- |
| Hub operation | Microsoft manages hub peerings and hub configuration, which means less operational overhead ([V-ARCH]). | Your team runs them. |
| Cross-hub routing | Managed by Virtual WAN ([V-ARCH]). | Peering is non-transitive. Cross-hub traffic needs user-defined routes ([V-ARCH]). |
| Trade-off | Microsoft says the scenarios are the same but resource management, flexibility and cost differ ([V-ARCH]). | More control, including IPv6 and NAT Gateway ([V-ARCH]). |

### Components, standards and interfaces

| Building block | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Virtual WAN and hubs | Shared transit. VWAN-REQ-001, 004 | Standard SKU. One address space per hub. | Network owner. Candidate plain-hub module exists (untested in Azure). |
| Hub gateways | Site-to-site, user VPN and ExpressRoute. VWAN-REQ-001, 005 | BGP, IPsec. Scale units set per gateway type ([V-GW]). | Network owner. Not implemented. |
| Secured hub firewall or NVA | Inspection. VWAN-REQ-002 | Routing intent and policies. | Network and security owners. Product TBD. |
| Spoke virtual networks | Consumer boundary. VWAN-REQ-001, 002 | Hub connection, [VNet pattern](../../patterns/networking/virtual-network.md) and [VNet standard](../../standards/virtual-network.md). | Consumer owners. |
| Identity, telemetry, cost | VWAN-REQ-003, 005 | Azure RBAC, diagnostic settings, tags. | Enterprise owners. Unverified. |

### Tiers

Basic supports site-to-site VPN only. Standard adds ExpressRoute, user
(point-to-site) VPN, transit, Azure Firewall and NVAs. You can upgrade Basic to
Standard but cannot revert. Basic cannot adjust gateway scale units
([V-ABOUT]). Microsoft recommends Standard for production ([V-WAF]).

### Hub addressing

- The hub address space cannot be changed after the hub is created. It must not
  overlap other hubs, on-premises networks or connected virtual networks
  ([V-HUB]).
- The minimum is /24. Microsoft recommends /23 or larger ([V-HUB]).
- With Azure Firewall, the minimum is /22 ([V-HUB], [V-FAQ]).
- This design recommends reserving /22 wherever a firewall could be added,
  because the range cannot be changed later. The cost is more reserved address
  space.
- Microsoft recommends contiguous ranges for each hub's spokes, to allow route
  summarisation ([V-WAF]).

### Routing and segmentation: choose per hub

Choose one of two models for each hub and record it.

| Model | Fits when | Gives up |
| --- | --- | --- |
| Secured hub with routing intent | Traffic must be inspected by a firewall or NVA. Firewall rules and spoke NSGs then enforce segmentation. | Custom route tables on that hub. |
| Custom route tables | Segments must be isolated by routing, and central inspection through routing intent is not required. | Routing intent on that hub. |

Routing intent cannot be used with custom route tables. It requires no custom
route tables and no static routes in `defaultRouteTable` to a virtual network
connection ([V-RI]). Microsoft guidance also recommends custom route tables for
segmentation ([V-WAF], [V-SEC]). Both cannot apply to one hub.

Microsoft says to configure routing intent to secure inter-hub and
branch-to-branch traffic, even within a single hub ([V-SHUB]).

Two limits restrict mixing models between hubs:

- Inter-hub traffic inspection requires routing intent on all hubs, so that
  traffic is routed symmetrically ([V-RI]). This design infers that a mix of
  models cannot deliver inter-hub inspection.
- [V-RI] also says virtual WANs with custom route tables cannot use routing
  intent. Test a mixed-model virtual WAN before relying on it (see
  [conflicts](#source-conflicts-and-unchecked-items)).

#### Before you enable routing intent

- **Changes to `defaultRouteTable` are irreversible.** Removing routing intent
  does not restore the previous configuration. Microsoft recommends saving a
  copy of gateways, connections and route tables first ([V-RI]).
- Enabling it affects which prefixes are advertised to on-premises ([V-RI]).
  Review on-premises route filters. Test advertisements before and after.
- Check availability. It is not available in Azure operated by 21Vianet. Azure
  Government has limited NVA support and no SaaS option ([V-RI]).
- Check your NVA. Among NVAs, only `checkpoint`, `fortinet-ngfw`,
  `fortinet-ngfw-and-sdwan` and `cisco-tdv-vwan-nva` can be the next hop. Palo
  Alto Cloud NGFW can be the next hop as SaaS ([V-RI]).

#### Required settings

- The private traffic policy matches only RFC 1918 ranges by default. Add other
  private ranges explicitly ([V-ARCH]), on every hub that has routing intent.
  They do not propagate to other hubs, so this is needed for connectivity
  ([V-RI]).
- Where some hubs have no routing intent, their connections must propagate to
  the `defaultRouteTable` of each hub that has it. Otherwise connections on the
  secured hub cannot send packets to the non-secured hub ([V-RI]).
- Spoke route tables need "Propagate gateway routes" set to Yes ([V-RI]).
- Enable route table network policies on private endpoint subnets. By default,
  on-premises traffic to private endpoints bypasses the routing intent next hop.
  This causes asymmetric routing, which can lead to loss of connectivity
  ([V-RI]).

**Fixed module setting.** The [VNet module](../../../infra/terraform/modules/networking/virtual-network)
sets private endpoint network policies to `Enabled`.
The composition test `PSC_STD_006_endpoint_subnet_policies` checks that planned setting.
The consumer owner still reads each deployed subnet:

```bash
az network vnet subnet show --resource-group <resource-group> \
  --vnet-name <vnet-name> --name <subnet-name> \
  --query privateEndpointNetworkPolicies
```

The subnet setting passes if the result is `RouteTableEnabled` or `Enabled`
([V-PE]). This check alone cannot prove inspection. From an on-premises
client, confirm private DNS resolution and match a test connection to its
firewall log. Verify the return path and an expected denial. These checks
have not run in Azure.

#### Limitations

- A hub has at most two routing policies, each with one next hop ([V-ARCH]).
- A secured hub firewall is shared by every spoke and branch ([V-ARCH]). A hub
  can host only one integrated NVA ([V-ARCH]).
- Forced tunnel mode does not support DNAT and can cause asymmetric routing
  ([V-ARCH]). It became generally available for Azure Firewall in November 2025
  and for NGFW NVAs and SaaS in May 2026 ([V-NEW]).
- With an NVA or SaaS private next hop and additional private prefixes, changing
  routing intent fails. Remove the prefixes, make the change, then add them
  again ([V-NEW]). Plan for the effect of their absence during the change.
- ExpressRoute-to-ExpressRoute transit through the hub firewall needs a support
  case and is not compatible with ExpressRoute Global Reach ([V-RI]).
- IPsec over ExpressRoute works with routing intent if Azure Firewall allows
  traffic between the VPN tunnel endpoints. The maximum is 1 Gbps per tunnel
  ([V-RI]).

#### Storage public endpoints in the same region

Traffic to the public IP address of a storage account in the hub's region can
skip your routing configuration, so a security appliance does not see it
([V-NEW]).

| Traffic from | What goes wrong | Mitigation |
| --- | --- | --- |
| Virtual networks | It is not sent to a security appliance in another Virtual WAN spoke. | Private Link, or an appliance in the hub. |
| On-premises (ExpressRoute, site-to-site or user VPN) | It bypasses security appliances in the hub or a spoke. With both private and internet routing policies, ExpressRoute connections cannot reach storage public IP addresses. | Private Link. If not feasible, end on-premises connectivity on an SD-WAN or dual-role NVA in the hub. |

### Limits and capacity

Documented limits as checked. Confirm them again before design.

| Item | Limit or behaviour | Source |
| --- | --- | --- |
| Hub router default | 2 routing infrastructure units: 3 Gbps aggregate and 2,000 connected VMs. 3 units also give 3 Gbps. | [V-HUB] |
| Hub router maximum | 50 units: 50 Gbps and 50,000 VMs | [V-HUB] |
| Single TCP flow | Performance degrades above 1.5 Gbps | [V-HUB] |
| Routes per hub | 10,000 | [V-HUB] |
| VPN branch connections per hub | 1,000 | [V-LIM] |
| Site-to-site VPN gateway, ExpressRoute gateway | 20 Gbps aggregate each | [V-LIM] |
| User VPN users per hub | 100,000 | [V-LIM] |
| Virtual network connections per hub without routing intent | 500 minus the number of hubs in the virtual WAN | [V-LIM] |
| Virtual network address spaces per hub with private routing intent | 600, not adjustable. Microsoft recommends adding a hub above 540. | [V-RI] |
| Private endpoints per hub | 4,000, not adjustable | [V-PL] |
| ExpressRoute circuits per hub | 8 across peering locations. 4 in the same location. | [V-ER] |
| Scale units | ExpressRoute: 2 Gbps each, up to 10. VPN: 500 Mbps each. | [V-ER], [V-FAQ] |

**Size the hub router differently with routing intent.** Traffic sent by routing
intent does not pass through the hub router. You do not need extra router units
to forward it. You might still need more units for the number of spoke VMs
([V-RI]). Size inspected throughput on the firewall or NVA.

Scaling behaviour:

- The hub router autoscales on spoke VMs and processed data, but not instantly.
  It can take up to 25 minutes ([V-HUB]).
- Set the minimum units to match the workload, because autoscale never goes
  below it ([V-HUB]).
- Router autoscaling can affect connectivity to private endpoints ([V-HUB]).
- Changing ExpressRoute gateway scale units can cause TCP reconnects and affect
  private endpoints ([V-FAQ]). Microsoft recommends scaling ahead of demand
  ([V-PL]).
- For user VPN gateway changes, plan for downtime ([V-FAQ]).
- Treat gateway sizing as a manual task (see
  [conflicts](#source-conflicts-and-unchecked-items)).

### Zones and regional resilience

- Hub services other than Azure Firewall are deployed across availability zones
  automatically where the region supports them ([V-FAQ]).
- An existing firewall cannot be made zonal. Delete and redeploy it. If a
  region gains zones later, recreate the gateways ([V-FAQ]).
- Newer reliability guidance says new firewalls are zone-redundant by default
  and that Azure is migrating existing nonzonal firewalls during 2026
  ([V-FWREL]). It does not mention secured hubs. Check the zones of the deployed
  firewall (see [conflicts](#source-conflicts-and-unchecked-items)).
- If the region of the virtual WAN resource fails, hubs keep working but you
  cannot create new hubs ([V-FAQ]).
- Redundant hubs in one region protect against gateway failure. Only multiple
  regions protect against region loss ([V-DR]).
- Microsoft recommends hubs in at least two regions, and VPN as ExpressRoute
  backup in the same hub with BGP preferring ExpressRoute ([V-WAF]).
- Known issue: two ExpressRoute circuits in the same peering location, both
  connected to multiple hubs, might affect connectivity to Azure resources.
  Connect at least one virtual network to each hub ([V-NEW]).
- For user VPN, Microsoft recommends the global profile and an address pool of
  double the expected user count ([V-WAF]).
- Hub routing infrastructure has a 99.95% SLA. Component SLAs are separate
  ([V-WAF], [V-FAQ]). The SLA document was not checked, and this figure is not
  a platform service level.

#### Losing a region

A second hub does not reconnect anything by itself. Build these before a failure,
then exercise them. Items without a source are design recommendations.

| Item | If region A is lost | Build beforehand |
| --- | --- | --- |
| Branches | Links to hub A only are cut off. | A gateway in hub B and links from each branch to both hubs ([V-DR]). Use BGP and test the switch. |
| ExpressRoute | A path through hub A only is lost. | A gateway and circuit connection in hub B. Follow Microsoft's ExpressRoute disaster recovery guidance linked from [V-DR]. Consider the circuit and peering location too. |
| User VPN | Clients drop and try to reconnect ([V-DR]). | A gateway in hub B with the same user VPN configuration, and the global profile ([V-DR], [V-GHP]). A hub-only profile does not move users. |
| Spokes | Spokes of hub A are attached only to it. This design assumes no automatic move. | Workload recovery in a spoke already connected to hub B. Consumer owners. |
| Firewall policy | Hub B needs its own firewall or NVA. A policy can serve firewalls in several regions. If the policy's region is down, you might not be able to change it, but linked firewalls keep operating ([V-FWPOL]). | Firewall in hub B with policy and routing intent applied. NVA behaviour was not checked. |
| DNS | Resolvers in the region A spoke are lost. | Resolvers in a region B spoke and clients able to use them. Not designed here. |

### Identity and encryption

- Network Contributor holds the permissions needed to create Virtual WAN
  resources. A virtual network connection needs
  `virtualHubs/hubVirtualNetworkConnections/write`,
  `virtualNetworks/peer/action` and `virtualhubs/hubRouteTables/read`.
  Referenced resources also need permissions, or the operation fails with
  `LinkedAccessCheckFailed` ([V-RBAC]).
- Do not copy the "Virtual WAN reader" sample custom role on [V-RBAC]. It grants
  `virtualWans/*`, `virtualHubs/*` and gateway `/*` actions, which is write
  access.
- User VPN supports certificate, RADIUS and Microsoft Entra ID authentication.
  Entra ID needs OpenVPN. Microsoft recommends Entra ID with Conditional Access
  and multifactor authentication, managed identities for pipelines, and custom
  roles where Network Contributor is too broad ([V-SEC]).
- For user VPN with Entra ID, use the Microsoft-registered Azure VPN Client app
  ([V-SEC]).

**Encrypt every path by default.** [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md)
requires encrypted transport on external and internal connections. An unencrypted
path needs a documented exception: affected data and path, compensating controls,
accountable approver, and review or expiry date.

- ExpressRoute private peering is not encrypted by default ([V-ARCH]).
  Microsoft recommends IPsec over ExpressRoute where encryption is needed
  ([V-SEC]).
- Virtual WAN has no capability that encrypts traffic between a hub and its
  virtual networks, or between hubs ([V-ZT]). This design recommends
  application-layer TLS on those paths.
- If the same prefixes are advertised on both paths, Azure uses ExpressRoute
  without VPN protection ([V-ENC]).
- With routing intent, the firewall rule and per-tunnel limit under
  [routing intent behaviour](#routing-and-segmentation-choose-per-hub) apply.

Keys, certificates and logs:

- Microsoft recommends keeping pre-shared keys and certificates in Key Vault
  ([V-SEC]). See the
  [secrets platform](../security/secrets-key-management-platform.md) and the
  [Key Vault standard](../../standards/key-vault.md).
- Key Vault storage does not keep values out of Terraform state. Pre-shared keys
  and RADIUS secrets that Terraform sets on connections or VPN configurations can
  persist in state and plan files ([TF-SENS]). Whether the Virtual WAN resources
  can omit them was not checked.
- Require encrypted, access-restricted remote state and protected plan files.
  Keep secrets out of pipeline logs. Write and test a rotation procedure.
- Avoid DES, 3DES and MD5 ([V-WAF]).
- Use virtual network flow logs, not NSG flow logs, which retire on 30 September
  2027 ([V-SEC]).

### Monitoring and alerts

Resource logs are not collected until you create a diagnostic setting. Network
Insights gives a topology view ([V-MON]).

| Signal | Content | Source |
| --- | --- | --- |
| Hub metrics | `BgpPeerStatus`, `CountOfRoutesAdvertisedToPeer`, `CountOfRoutesLearnedFromPeer`, `RoutingInfrastructureUnits`, `SpokeVMUtilization`, `VirtualHubDataProcessed` | [V-REF] |
| VPN logs | Gateway, IKE, Route and Tunnel diagnostic logs for site-to-site. Gateway, IKE and P2S for user VPN. | [V-REF] |
| Azure Firewall logs and health | `AZFWNetworkRule`, `AZFWApplicationRule`, `AZFWNatRule`, `AZFWThreatIntel`, `AZFWIdpsSignature` tables and the `FirewallHealth` metric | [V-FWLOG] |
| ExpressRoute circuit metrics | `ArpAvailability`, `BgpAvailability`, `BitsInPerSecond` | [V-ERREF] |

This design requires, before traffic is onboarded:

- diagnostic settings for firewall traffic and threat logs, or the NVA vendor's
  equivalent (not checked)
- virtual network flow logs on spokes
- a log destination, retention period and security alert route, all adopter
  inputs.

Behaviour: with routing intent, the hub router metric misses flows that go
through the firewall instead ([V-REF]).

Microsoft's suggested alerts, with thresholds for the adopter to confirm:

- site-to-site: packet drops above 0, BGP peer status below 1, routes advertised
  or learned equal to 0, and gateway and tunnel bandwidth ([V-MON])
- ExpressRoute: CPU above 80%, and advertised routes above 950 against a limit
  of 1,000 ([V-MON])
- user VPN: connection count, and route count near the limit (IKEv2 255, OpenVPN
  1,000) ([V-MON])
- firewall: SNAT port utilisation above 95% ([V-MON])
- Resource Health on virtual hubs, VPN, ExpressRoute and user VPN gateways, and
  Azure Firewall ([V-MON])
- gateway utilisation: alert at 70% and resize when sustained above 80%
  ([V-WAF]).

Known issue: activity log and resource change history are incomplete, with no
mitigation ([V-NEW]). Do not rely on them as the only audit record. Keep change
records in your deployment pipeline.

### Cost drivers

No prices are given and the pricing page was not checked.

- Meters include deployment hours, scale units, connection units, data
  processed, routing infrastructure units, firewall and hub-to-hub transfer
  ([V-ARCH]).
- Hub pricing applies even with no gateways ([V-HUB]). Basic hubs have no base
  fee or data processing fee ([V-PRICE]).
- Traffic sent by routing intent is not charged hub router data processing
  ([V-RI]).
- Virtual network connections incur peering charges, at global peering rates
  across regions ([V-ABOUT]). Hubs with a route map incur extra cost
  ([V-NEW]).
- Microsoft suggests direct spoke peering for high-volume flows to avoid hub
  processing ([V-WAF]). That path also bypasses hub inspection. Record it as a
  security exception.

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Connectivity subscription, resource groups, state | Enterprise supplies scope. Platform manages shared resources. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates self-managed hub and spoke networks. No Virtual WAN deployment. |
| Identity | Management roles and user VPN sign-in | Identity team supplies access. Platform reviews roles. See [identity platform](../security/platform-identity-access.md). | Assignments unverified. |
| Networking | Address plan, DNS, branches, circuits | Network team reserves space. Consumers approve flows. See [hybrid connectivity](hybrid-connectivity-platform.md) and [inspection](network-security-inspection-platform.md). | Reachability evidence missing. |
| Governance | GR-001 to GR-003, policy scopes, exceptions | Governance and security owners review. | No Virtual WAN controls. |
| Monitoring | Diagnostic settings, alerts, incidents | Operations supplies workspace and routing. Platform owns hub, gateway and firewall alerts (recommended). | See [central monitoring](../../patterns/management/central-monitoring.md). Not integrated. |

## Technical design and decisions

All decisions are recommendations for review. No ADR records a Virtual WAN
choice. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
(Recommended, not Accepted) proposes hub-spoke as the default and does not
decide between self-managed and Virtual WAN hubs. Choosing Virtual WAN needs
its own ADR.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| VWAN-DEC-001 | VWAN-REQ-001 | Standard Virtual WAN where the applicability tests above are met. Less hub operation, less routing control. | Recommended. [V-CAF], [V-WAF], [V-ARCH]. | Network and architecture owners. |
| VWAN-DEC-002 | VWAN-REQ-002 | Choose routing intent or custom route tables for each hub before onboarding. This design leans to a secured hub with routing intent where central inspection is required, on all hubs where inter-hub traffic must be inspected. Gives up custom route tables and adds the [constraints above](#routing-and-segmentation-choose-per-hub). | Recommended. [V-RI], [V-SEC]. Adopter input. | Network and security owners. |
| VWAN-DEC-003 | VWAN-REQ-003 | Scoped roles, Entra ID user VPN over OpenVPN, and encrypted transport on every path. Where Entra ID is not used, user VPN uses OpenVPN or IKEv2. Use IPsec for site-to-site VPN and over ExpressRoute. Use application-layer TLS between hubs and virtual networks, and between hubs (design recommendation). An unencrypted path needs a GR-002 exception with approver and expiry. Encryption adds setup and a routing risk. With routing intent, IPsec over ExpressRoute also needs a firewall rule and is limited to 1 Gbps per tunnel. | Recommended. GR-002, [V-SEC], [V-ENC], [V-ZT]. | Security owner. |
| VWAN-DEC-004 | VWAN-REQ-004 | Hubs in two regions where region loss must be survived, with the [second-region paths](#losing-a-region) built, and tested VPN backup for ExpressRoute. Adds cost and operation. | Recommended. [V-WAF], [V-DR]. | Network owner. |
| VWAN-DEC-005 | VWAN-REQ-005 | Set minimum router units and gateway scale units ahead of demand. With routing intent, size router units mainly on spoke VM count, and throughput on the firewall or NVA. Add hubs before per-hub limits. Headroom costs money. | Recommended. [V-HUB], [V-RI]. | Network and FinOps owners. |

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact |
| --- | --- | --- | --- |
| [Self-managed hub-spoke](hub-spoke-platform.md) | VWAN-DEC-001 | IPv6, fine routing control, few tunnels. | More hubs, peerings and routes to operate. |
| Basic Virtual WAN | VWAN-DEC-001 | Site-to-site VPN only, non-production. | No ExpressRoute, user VPN or firewall. |
| Single-region hub | VWAN-DEC-004 | Region loss is an accepted risk. | Lower cost. No regional recovery. |

## Security and threat model

Assets are routes, hub and gateway configuration, keys and certificates,
management permissions and traffic in transit. Trust boundaries are
operator-to-management, branch or user to hub, hub to spoke and hub to hub. No
formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| VWAN-THR-001: unintended lateral or egress path | VWAN-REQ-002, GR-001 | Routing model per hub, firewall policy and spoke NSGs. Network and security owners. | Allowed, denied and bypass tests missing, including Storage and direct peering. | Unaccepted. |
| VWAN-THR-002: traffic read in transit over ExpressRoute | VWAN-REQ-003, GR-002 | IPsec over ExpressRoute with distinct prefixes. Otherwise an approved GR-002 exception. | Path verification missing. | Unaccepted. |
| VWAN-THR-003: privileged change or over-broad role | VWAN-REQ-003 | Scoped roles. Do not use the sample reader role. Pipeline change records. | Access review missing. | Platform audit history is incomplete. |
| VWAN-THR-004: denial of service against hub public IPs | VWAN-REQ-004 | DDoS Network and IP Protection cannot cover them. Place internet ingress in protected spoke virtual networks, with a tested [routing choice](#internet-ingress-spokes) for each. | See [DDoS design](ddos-protection-platform.md). Untested. | Adopter risk owner must accept or choose another topology. |
| VWAN-THR-005: hub failure or saturation | VWAN-REQ-004, 005 | Regions, backup paths, capacity alerts. | Failover and load tests missing. | Unaccepted. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies or gap |
| --- | --- | --- | --- |
| VWAN-REQ-001–003 | [VNet component](../../patterns/networking/virtual-network.md), buildable | Spoke virtual network only. | Hub connection is not part of the module. Private endpoint network policies are fixed Enabled. Live inspection remains unverified. |
| VWAN-REQ-001–005 | [Plain-hub candidate](../../patterns/networking/vwan-standard.md), guidance | Standard WAN and isolated /23 hub only. | Module and example exist. Transit and secured-hub integration remain unverified. |

## Well-Architected Framework and evidence

Microsoft publishes a
[service guide for Virtual WAN and VPN Gateway][V-WAF]. This assessment is a
design lens, not certification.

| Pillar | Requirement and decision IDs | Guidance summary | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | VWAN-REQ-004; DEC-004 | Review limits and known issues, analyse failure modes, use multi-region hubs and VPN backup, test failover ([V-WAF]). | Targets and exercises missing. |
| Security | VWAN-REQ-002, 003; DEC-002, 003 | Segmentation, private endpoints, DDoS on spokes, Entra ID, strong IPsec ([V-WAF]). | Route-table segmentation conflicts with routing intent. |
| Cost Optimization | VWAN-REQ-005; DEC-005 | Model fixed and variable cost, set budgets and tags, right-size units ([V-WAF]). | Budget and prices not established. |
| Operational Excellence | VWAN-REQ-004, DEC-001 | Modular infrastructure as code, gated pipelines, progressive rollout, rollback ([V-WAF]). | Plain-hub candidate and runbook exist. Operations remain untested. |
| Performance Efficiency | VWAN-REQ-005; DEC-005 | Capacity planning, hub placement, more hubs beyond limits, GCMAES256, hub routing preference ([V-WAF]). | Performance tests missing. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check address overlap, limits and routing model. Confirm the prerequisites below. Create the connection. | Supply address space, flows, owners and test clients. | Candidate [runbook](../../runbooks/virtual-wan-operations.md) exists, untested. |
| Operations | Alerts, capacity, firewall rule requests, maintenance windows and incidents. | Report impact. Validate workload recovery. | Support hours TBD. |
| Change and transition | Save configuration, stage changes hub by hub, define stop conditions. | Test paths after change. | Routing intent changes cannot be rolled back automatically. |
| Exceptions and deprecation | Record approver, expiry and compensating controls. | Accept risk through the accountable authority. | None approved. |
| Offboarding | Remove connection, access and routes. | Confirm dependencies are gone. | Evidence TBD. |

Onboarding prerequisites for each spoke (owners are recommendations):

| Prerequisite | Owner |
| --- | --- |
| The virtual network has no VPN or ExpressRoute gateway and no Route Server ([V-CONN]). | Consumer owner. |
| Private endpoint subnets have route table network policies enabled, where routing intent applies. | Consumer owner. |
| Spoke route tables have "Propagate gateway routes" set to Yes. | Consumer owner. |
| The platform pipeline identity has the [connection permissions](#identity-and-encryption), including on the consumer virtual network. | Consumer subscription owner grants. Platform owner requests. |
| A plain hub has NSGs and an approved flow matrix, or route isolation. | Consumer and security owners. |
| An ingress or Bastion spoke has its default route propagation setting chosen. | Network and security owners. |

**Warning:** if the hub has VPN gateways, connecting a virtual network, or any
other write to a connected one, can disconnect user VPN clients. Site-to-site
tunnels and BGP sessions can also reconnect ([V-CONN]). Schedule these changes.

Operational facts:

- Maintenance windows cover the hub router and the site-to-site, user VPN and
  ExpressRoute gateways, with a minimum of 5 hours ([V-MAINT]).
- Creating a hub takes 5 to 7 minutes, or about 30 minutes with a gateway
  ([V-HUB]).
- Update spoke virtual network address spaces one at a time ([V-NEW]).
- The portal cannot update connection routing when the hub and gateway are in
  different resource groups. Use Terraform, CLI, PowerShell or REST ([V-NEW]).
- Microsoft recommends infrastructure as code, phased rollout and versioned
  rollback ([V-WAF]). This repository uses Terraform.

Retirements and changes to check:

- The Azure VPN Client for Linux preview retired on 31 August 2026
  ([V-NEW]). Check that affected users can connect with a supported client.
- VMware SD-WAN is now Arista VeloCloud. New deployments on the older version
  were to be blocked from July 2026 ([V-NEW]).
- Azure Virtual Network Manager integration was still in preview on 2026-12-08.
  It has no service level agreement and is not recommended for production
  ([V-VNM]).
- Connection policies were in preview in March 2026 ([V-NEW]). Their current
  status was not separately rechecked.
- FastPath is enabled by default for ExpressRoute Direct with at least 5 scale
  units ([V-ER]).
- ExpressRoute ECMP (equal-cost multi-path) is not enabled by default. Creating
  a route map upgrades the hub and enables it ([V-NEW]).

## Deployment and guardrails

The candidate [pattern](../../patterns/networking/vwan-standard.md), [module](../../../infra/terraform/modules/networking/virtual-wan/README.md), [example](../../../infra/terraform/examples/virtual-wan/README.md) and [runbook](../../runbooks/virtual-wan-operations.md) exist. Their scope is described below. Cross-domain
composition belongs only in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
which builds VNet peerings and has no Virtual WAN resources. State ownership, locking and backup are adopter inputs.
State must also meet the [secret protections](#identity-and-encryption) above.

### Build order and checks

This order is a design recommendation, not a Microsoft sequence. It is not tested
and the [candidate runbook](../../runbooks/virtual-wan-operations.md) is untested.

1. Record the ADR, tier, regions, hub and spoke ranges, routing model per hub and
   encryption exceptions. Done when the accountable owners have recorded them.
2. [Create the virtual WAN][V-S2S] as Standard. Done when its type shows
   Standard.
3. [Create each hub][V-S2S]. **Fix the address space first. It cannot change.**
   Done when the hub routing status shows `Provisioned` ([V-HUB]).
4. Add the [site-to-site][V-S2S], [ExpressRoute][V-ERP] or [user VPN][V-P2S]
   gateways you need. Done when each shows successful provisioning.
5. For a secured hub, [add the firewall][V-SHUB] or NVA, its policy and
   diagnostic settings. Check its availability zones. Done when the hub shows as
   secured and logs arrive.
6. Set routing. Save gateways, connections and route tables first. Then
   configure [routing intent][V-RI] (**not reversible to the previous
   configuration**) or [custom route tables][V-ISO]. Done when the hub's
   [effective routes][V-EFF] show the intended next hops.
7. Connect [branches][V-S2S], circuits and users. Verify the site and circuit
   connections in use. For BGP sessions, check each expected peer is up and
   both sides learn only approved prefixes. For user VPN, test sign-in and
   access to a permitted destination.
8. [Connect each spoke][V-CONN] after its onboarding prerequisites. Done when
   effective routes on a spoke VM network interface show the expected routes,
   including `0.0.0.0/0` only where intended ([V-EFF]).
9. Test one allowed and one denied flow for each segment, in both directions.
   Check the permitted connection reaches its destination. Match the denial
   to the intended control. A spoke rule can block traffic before the firewall.
   For inspected flows, correlate logs at each firewall on the path.
10. Exercise [region loss](#losing-a-region) and ExpressRoute failover in an
    authorised environment. Done when results meet the adopter's targets.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, gap and owner |
| --- | --- | --- | --- | --- |
| VWAN-REQ-002, GR-001 | None for Virtual WAN | None | Built-in "Virtual Hubs should be protected with Azure Firewall" ([V-POL]). Not assigned. | Manual route and flow review. Policy and network owners. |
| VWAN-REQ-003, GR-002 | None | None | None | Verify actual path encryption. Security owner. |
| VWAN-REQ-003, GR-003 | None | None | None | Tag controls for Virtual WAN resources needed. Policy owner. |

Existing virtual network controls apply to spoke virtual networks only. See the
[VNet pattern](../../patterns/networking/virtual-network.md#guardrail-lifecycle-mapping).

## Source conflicts and unchecked items

| Topic | Conflict | Treatment here |
| --- | --- | --- |
| Mixed routing models | The [V-RI] prerequisite is per hub (no custom route tables on the hub). Its known limitations exclude virtual WANs with custom route tables. | Unresolved. Test before relying on mixed hubs. |
| Firewall zones | [V-FAQ] says delete and redeploy to make a firewall zonal. [V-FWREL] says Azure is migrating nonzonal firewalls and does not mention secured hubs. | Check the deployed firewall's zones. |
| User VPN maximum throughput | [V-LIM] and [V-FAQ] say 200 Gbps. The [V-FAQ] table shows 200 scale units as 100 Gbps. | No maximum stated. Confirm with Microsoft. |
| User VPN instances | [V-DR] says scale units 1 to 20 deploy one instance. [V-FAQ] says two. | Unresolved. |
| VPN per-tunnel throughput | [V-LIM] says 1 Gbps. The [V-FAQ] table reaches 2,300 Mbps at 20 scale units. | Test before relying on a figure. |
| Firewall SNAT | [V-MON] suggests NAT Gateway. [V-ARCH] says it is unsupported in a hub. | Follow [V-ARCH]. |
| Gateway autoscaling | [V-WAF] says gateways do not scale automatically and also lists gateway autoscaling. | Size gateways manually. |
| Metric names | [V-ARCH] and [V-WAF] use names absent from the [V-REF] hub list. | Use [V-REF] names. |
| Zone-redundant VPN gateway | [V-WAF] advises a zone-redundant SKU and links the virtual network gateway article. [V-FAQ] says hub gateways are zonal automatically. | Our reading: the advice does not apply to hub gateways. |
| Azure VPN Client app registration | [V-SEC] says to use the Microsoft-registered app configuration. [V-WAF] says to register the Azure VPN application in your tenant. | Follow [V-SEC]. |

Not checked: SLA document, pricing page, regional availability, NVA hub page,
Insights page, user VPN Entra ID setup, other Azure Policy built-in
definitions, route map limits, firewall limits and performance, the Cloud Adoption Framework
Virtual WAN topology page, a reliability guide (the expected address returned
404), and whether network security groups or user-defined routes can be applied
inside a hub.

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

The current [pattern](../../patterns/networking/vwan-standard.md), [module](../../../infra/terraform/modules/networking/virtual-wan/README.md), [example](../../../infra/terraform/examples/virtual-wan/README.md) and [runbook](../../runbooks/virtual-wan-operations.md) are scoped candidates that provision an isolated Standard WAN and plain /23 hub. It supplies no gateway, firewall, routing intent or transit. The /23 cannot fit the /22 secured-hub design. Use another hub or replacement before adding that design.

Follow the pattern requirement dispositions and numbered runbook checks. Keep unperformed client, denial, telemetry, performance and recovery checks open.

## Endpoint policy verification

The [VNet module](../../../infra/terraform/modules/networking/virtual-network/main.tf) fixes `private_endpoint_network_policies` to `Enabled` on its subnets.
The [composition mock](../../../infra/terraform/environments/reference-landing-zone/tests/network_composition.tftest.hcl) names `PSC_STD_006_endpoint_subnet_policies`.
It checks planned settings, not effective NSG enforcement, route selection, service support or regional availability.
Retain the client, denied-path, return-route, DNS and inspection checks for the selected service.

## Promotion gates and acceptance

These are example gates. The repository owner agrees decision rights.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Applicability, routing model, addressing and risks ready for review? | Network and architecture owners; unverified. |
| Architecture approval | ADR, threat model, DDoS risk, operations and exceptions accepted? | Architecture, security, engineering and operations; missing. |
| Deployable | Components, controls, tests and runbooks verified? | Engineering, security and operations; missing. |

Architecture approval, deployability and authorisation to deploy in an
environment are separate.

## Validation checklist

- [ ] Confirm Virtual WAN applies, including IPv6 and routing control needs.
- [ ] Record regions, hub count, hub and spoke ranges and targets.
- [ ] Record every unencrypted path as a GR-002 exception.
- [ ] Choose the routing model for each hub and record it.
- [ ] Recheck limits, regional availability and the conflicts above.
- [ ] Accept or reject the unprotected hub public IP risk.
- [ ] Pass every check in the [build order](#build-order-and-checks).
- [ ] Test permitted and denied paths, failover and capacity in an authorised environment.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| VWAN-OPEN-001 | VWAN-REQ-001–005 | Agreed targets, contract and acceptance for the [Virtual WAN standard](../../standards/virtual-wan.md) missing. | Network and repository owners | Dated agreement. | Open |
| VWAN-OPEN-002 | VWAN-DEC-001, 002 | No ADR for Virtual WAN or routing model. | Architecture owner | Recorded decision. | Open |
| VWAN-OPEN-003 | VWAN-REQ-001–005 | Plain-hub pattern, module, example and runbook exist. Transit controls and Azure outcomes remain unverified. | Engineering and policy owners | Tested revision. | Open |
| VWAN-OPEN-004 | VWAN-THR-004 | Hub public IPs outside DDoS Protection tiers. | Security and risk owners | Risk acceptance. | Open |
| VWAN-OPEN-005 | VWAN-SRC-003 | Source conflicts and unchecked items. | Evidence verifier | Recheck before use. | Open |
| VWAN-OPEN-006 | VWAN-REQ-002 | VNet module fixes `private_endpoint_network_policies` to `Enabled` (checked by `PSC_STD_006_endpoint_subnet_policies` mock), but live inspection, NSG and route enforcement remain unverified in Azure. | Network and engineering owners | Azure subnet readback and live inspection test. | Open |

## Related artefacts and sources

- [Hub-and-spoke platform](hub-spoke-platform.md),
  [DDoS Protection platform](ddos-protection-platform.md),
  [hybrid connectivity](hybrid-connectivity-platform.md),
  [network security and inspection](network-security-inspection-platform.md),
  [private connectivity](private-service-connectivity-platform.md).
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md),
  [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).

Microsoft Learn, checked 2026-12-08:

- V-ABOUT: [Virtual WAN overview][V-ABOUT]
- V-FAQ: [FAQ][V-FAQ]
- V-HUB: [hub settings][V-HUB]
- V-GW: [gateway settings][V-GW]
- V-ER: [ExpressRoute in Virtual WAN][V-ER]
- V-RI: [routing intent and policies][V-RI]
- V-RBAC: [roles and permissions][V-RBAC]
- V-MON: [monitoring][V-MON]
- V-REF: [monitoring data reference][V-REF]
- V-NEW: [what's new and known issues][V-NEW]
- V-DR: [disaster recovery design][V-DR]
- V-SEC: [secure Virtual WAN][V-SEC]
- V-ZT: [Zero Trust principles for Virtual WAN][V-ZT]
- V-PRICE: [pricing concepts][V-PRICE]
- V-PL: [Private Link with Virtual WAN][V-PL]
- V-MAINT: [customer-controlled maintenance][V-MAINT]
- V-ENC: [VPN over ExpressRoute][V-ENC]
- V-ARCH: [hub-spoke architecture with Virtual WAN][V-ARCH]
- V-WAF: [Well-Architected service guide][V-WAF]
- V-CAF: [Cloud Adoption Framework network topology][V-CAF]
- V-LIM: [service limits][V-LIM]
- V-BAS: [Azure Bastion FAQ][V-BAS]
- V-FWREL: [reliability in Azure Firewall][V-FWREL]
- V-POL: [networking built-in policy reference][V-POL]
- V-SHUB: [secured virtual hub][V-SHUB]
- V-ANY: [any-to-any routing scenario][V-ANY]
- V-ISO: [isolating virtual networks][V-ISO]
- V-EFF: [virtual hub effective routes][V-EFF]
- V-S2S: [site-to-site connection tutorial][V-S2S]
- V-ERP: [ExpressRoute connection tutorial][V-ERP]
- V-P2S: [user VPN connection tutorial][V-P2S]
- V-CONN: [connect a virtual network to a hub][V-CONN]
- V-GHP: [global and hub VPN profiles][V-GHP]
- V-VNM: [Virtual Network Manager integration][V-VNM]
- V-BASIP: [Bastion IP-based connection][V-BASIP]
- V-AGW: [Application Gateway infrastructure configuration][V-AGW]
- V-AGWP: [private Application Gateway deployment][V-AGWP]
- V-PE: [private endpoint network policies][V-PE]
- V-FWPOL: [Azure Firewall Policy][V-FWPOL]
- V-FWLOG: [Azure Firewall monitoring data][V-FWLOG]
- V-ERREF: [ExpressRoute monitoring data][V-ERREF]

HashiCorp, checked 2026-12-08:

- TF-SENS: [sensitive data in Terraform state][TF-SENS]

[V-ABOUT]: https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-about
[V-FAQ]: https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-faq
[V-HUB]: https://learn.microsoft.com/en-us/azure/virtual-wan/hub-settings
[V-GW]: https://learn.microsoft.com/en-us/azure/virtual-wan/gateway-settings
[V-ER]: https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-expressroute-about
[V-RI]: https://learn.microsoft.com/en-us/azure/virtual-wan/how-to-routing-policies
[V-RBAC]: https://learn.microsoft.com/en-us/azure/virtual-wan/roles-permissions
[V-MON]: https://learn.microsoft.com/en-us/azure/virtual-wan/monitor-virtual-wan
[V-REF]: https://learn.microsoft.com/en-us/azure/virtual-wan/monitor-virtual-wan-reference
[V-NEW]: https://learn.microsoft.com/en-us/azure/virtual-wan/whats-new
[V-DR]: https://learn.microsoft.com/en-us/azure/virtual-wan/disaster-recovery-design
[V-SEC]: https://learn.microsoft.com/en-us/azure/virtual-wan/secure-virtual-wan
[V-ZT]: https://learn.microsoft.com/en-us/security/zero-trust/azure-virtual-wan
[V-PRICE]: https://learn.microsoft.com/en-us/azure/virtual-wan/pricing-concepts
[V-PL]: https://learn.microsoft.com/en-us/azure/virtual-wan/howto-private-link
[V-MAINT]: https://learn.microsoft.com/en-us/azure/virtual-wan/customer-controlled-maintenance
[V-ENC]: https://learn.microsoft.com/en-us/azure/virtual-wan/vpn-over-expressroute
[V-ARCH]: https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke-virtual-wan-architecture
[V-WAF]: https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-virtual-wan
[V-CAF]: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/define-an-azure-network-topology
[V-LIM]: https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits#azure-virtual-wan-limits
[V-BAS]: https://learn.microsoft.com/en-us/azure/bastion/bastion-faq
[V-FWREL]: https://learn.microsoft.com/en-us/azure/reliability/reliability-firewall
[V-POL]: https://learn.microsoft.com/en-us/azure/networking/policy-reference
[V-SHUB]: https://learn.microsoft.com/en-us/azure/firewall-manager/secured-virtual-hub
[V-ANY]: https://learn.microsoft.com/en-us/azure/virtual-wan/scenario-any-to-any
[V-ISO]: https://learn.microsoft.com/en-us/azure/virtual-wan/scenario-isolate-vnets
[V-EFF]: https://learn.microsoft.com/en-us/azure/virtual-wan/effective-routes-virtual-hub
[V-S2S]: https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-site-to-site-portal
[V-ERP]: https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-expressroute-portal
[V-P2S]: https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-point-to-site-portal
[V-CONN]: https://learn.microsoft.com/en-us/azure/virtual-wan/howto-connect-vnet-hub
[V-GHP]: https://learn.microsoft.com/en-us/azure/virtual-wan/global-hub-profile
[V-VNM]: https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-network-manager-integration
[V-BASIP]: https://learn.microsoft.com/en-us/azure/bastion/connect-ip-address
[V-AGW]: https://learn.microsoft.com/en-us/azure/application-gateway/configuration-infrastructure
[V-AGWP]: https://learn.microsoft.com/en-us/azure/application-gateway/application-gateway-private-deployment
[V-PE]: https://learn.microsoft.com/en-us/azure/private-link/disable-private-endpoint-network-policy
[V-FWPOL]: https://learn.microsoft.com/en-us/azure/firewall-manager/policy-overview
[V-FWLOG]: https://learn.microsoft.com/en-us/azure/firewall/monitor-firewall-reference
[V-ERREF]: https://learn.microsoft.com/en-us/azure/expressroute/monitor-expressroute-reference
[TF-SENS]: https://developer.hashicorp.com/terraform/language/manage-sensitive-data
