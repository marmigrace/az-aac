---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Virtual WAN networking platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; no Terraform, controls or Azure verification for Virtual WAN |
| Version | 0.1 |
| Domain | Networking; security, identity, governance and management dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; Microsoft Learn sources checked on that date |

## Business need and platform outcome

An organisation with many branches, several Azure regions or remote users can
spend significant effort running its own hubs, peerings and transit routes.
This design describes a shared connectivity platform in which Microsoft manages
the hub network and the platform team manages connections, routing and security.
Sponsor, targets and acceptance are inputs from the adopting organisation.

Microsoft describes Virtual WAN as bringing networking, security and routing
functions together in a single operational interface ([V-ABOUT]).

## Applicability and boundaries

Microsoft recommends Virtual WAN where you need multi-region global
connectivity, SD-WAN, more than 30 branch sites, or transit between VPN and
ExpressRoute ([V-CAF]). It recommends a self-managed hub-spoke where you need
no full mesh, have fewer than 30 IPsec site-to-site tunnels per region, or need
full control and granularity of routing ([V-CAF]).

Do not choose this design where:

- workloads, hybrid links or remote users need IPv6. Microsoft says to choose a
  self-managed hub-spoke ([V-ARCH]). Advertising IPv6 prefixes from on-premises
  breaks IPv4 connectivity for Azure resources ([V-FAQ]);
- you need NAT Gateway in the hub. It is not supported there ([V-ARCH]);
- you need Azure DDoS Network or IP Protection on hub public IP addresses.
  Hub public IP addresses do not support DDoS Protection ([V-WAF]). See the
  [DDoS Protection platform](ddos-protection-platform.md).

This design excludes workload networks inside spokes, application ingress,
private endpoint and DNS design (see the
[private connectivity platform](private-service-connectivity-platform.md)), and
the choice of firewall or network virtual appliance (NVA).

Regions, hub count, address ranges, throughput, availability targets, firewall
or NVA product, and routing model are adopter inputs. None is chosen here.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended: spoke virtual network connections, branch site-to-site VPN, ExpressRoute and user VPN, each by request. Eligible consumers TBD. | Network and consumer owners; agreement unverified. |
| Variants and prerequisites | Standard Virtual WAN with plain or secured hubs. Non-overlapping addresses, regions, identity and flow matrix required. | Network owner; inputs unverified. |
| Service expectations | Availability, support hours, throughput, latency, RTO, RPO and change notice TBD. | Platform owner; no commitment. |
| Ownership and boundaries | Platform operates the virtual WAN, hubs, gateways and routing; consumers own spokes and workload controls; enterprise teams supply identity, governance and telemetry. | Escalation path unverified. |

## Requirements and traceability

These are design-scoped responses to the request and existing guardrails, not
approved enterprise requirements. No requirement register exists for Virtual
WAN under `architecture/requirements/`.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| VWAN-SRC-001 | Request for a reusable Virtual WAN platform design | Business requirements unverified. |
| VWAN-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here. |
| VWAN-SRC-003 | Microsoft Learn pages listed under [sources](#related-artefacts-and-sources) | Checked 2026-12-08; not tested in Azure. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| VWAN-REQ-001 | Offer shared any-to-any connectivity through a defined interface (VWAN-SRC-001). | Consumer contract and topology approval TBD. | VWAN-DEC-001. | Onboarding and reachability tests; none yet. |
| VWAN-REQ-002 | Limit ingress, egress and inter-segment paths to documented needs (VWAN-SRC-002). | GR-001 flow matrix; permitted and denied paths. | VWAN-DEC-002. | Path tests in both directions, including bypass; none yet. |
| VWAN-REQ-003 | Protect transport and management access, and tag shared resources (VWAN-SRC-002). | GR-002 approved transport; GR-003 tag keys. | VWAN-DEC-003. | Encryption, access and tag evidence missing. |
| VWAN-REQ-004 | Survive the failures the adopter names (VWAN-SRC-001). | Availability, RTO and RPO TBD. | VWAN-DEC-004. | Failover exercises missing. |
| VWAN-REQ-005 | Manage limits, capacity and cost (VWAN-SRC-001). | Traffic, headroom and budget TBD. | VWAN-DEC-005. | Load and cost measurements missing. |

## Platform architecture

### Topology and flows

Editable source: [logical view](../../diagrams/virtual-wan-platform-logical.mmd)
and [deployment view](../../diagrams/virtual-wan-platform-deployment.mmd). No
rendered image exists and neither view has been visually checked.

The logical view shows one virtual WAN with hubs in two regions. Spokes,
branches, ExpressRoute circuits and users connect to a hub. Hubs connect to
each other. A secured hub sends selected traffic to a firewall or NVA. Both
hubs are drawn with an optional firewall because inter-hub inspection needs
routing intent on all hubs. A spoke that hosts Bastion behind a secured hub
has `0.0.0.0/0` propagation disabled. The deployment view shows resource
placement and the proposed deployment path.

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
- Shared services such as DNS and Bastion go in a spoke, using the virtual hub
  extension pattern ([V-ARCH]).
- With a secured hub, `AzureBastionSubnet` must be in a virtual network whose
  hub connection has `0.0.0.0/0` propagation disabled ([V-BAS]). Propagation is
  on by default for virtual network connections, so turn it off for the Bastion
  spoke.

### Compared with self-managed hub-spoke

| Concern | Virtual WAN | [Self-managed hub-spoke](hub-spoke-platform.md) |
| --- | --- | --- |
| Hub operation | Microsoft manages hub peerings and hub configuration, which means less operational overhead ([V-ARCH]). | Your team runs them. |
| Cross-hub routing | Managed by Virtual WAN ([V-ARCH]). | Peering is non-transitive; cross-hub traffic needs user-defined routes ([V-ARCH]). |
| Trade-off | Microsoft says the scenarios are the same but resource management, flexibility and cost differ ([V-ARCH]). | More control, including IPv6 and NAT Gateway ([V-ARCH]). |

### Components, standards and interfaces

| Building block | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Virtual WAN and hubs | Shared transit; VWAN-REQ-001, 004 | Standard SKU; one address space per hub. | Network owner; not implemented. |
| Hub gateways | Site-to-site, user VPN and ExpressRoute; VWAN-REQ-001, 005 | BGP, IPsec; scale units set per gateway type ([V-GW]). | Network owner; not implemented. |
| Secured hub firewall or NVA | Inspection; VWAN-REQ-002 | Routing intent and policies. | Network and security owners; product TBD. |
| Spoke virtual networks | Consumer boundary; VWAN-REQ-001, 002 | Hub connection; [VNet pattern](../../patterns/networking/virtual-network.md). | Consumer owners. |
| Identity, telemetry, cost | VWAN-REQ-003, 005 | Azure RBAC, diagnostic settings, tags. | Enterprise owners; unverified. |

### Tiers

Basic supports site-to-site VPN only. Standard adds ExpressRoute, user
(point-to-site) VPN, transit, Azure Firewall and NVAs. You can upgrade Basic to
Standard but cannot revert. Basic cannot adjust gateway scale units
([V-ABOUT]). Microsoft recommends Standard for production ([V-WAF]).

### Hub addressing

- The hub address space cannot be changed after the hub is created, and must
  not overlap other hubs, on-premises networks or connected virtual networks
  ([V-HUB]).
- The minimum is /24. Microsoft recommends /23 or larger ([V-HUB]).
- With Azure Firewall, the minimum is /22 ([V-HUB], [V-FAQ]).
- This design recommends reserving /22 wherever a firewall could be added,
  because the range cannot be changed later. The cost is more reserved address
  space.
- Microsoft recommends contiguous ranges for each hub's spokes, to allow route
  summarisation ([V-WAF]).

### Routing and segmentation: choose per hub

Routing intent cannot be used with custom route tables. It requires no custom
route tables and no static routes in `defaultRouteTable` to a virtual network
connection ([V-RI]). Microsoft guidance also recommends custom route tables for
segmentation ([V-WAF], [V-SEC]). Both cannot apply to one hub, so record the
choice for each hub.

Two limits restrict mixing models between hubs:

- inter-hub traffic inspection requires routing intent on all hubs, so that
  traffic is routed symmetrically ([V-RI]). This design infers that a mix of
  models cannot deliver inter-hub inspection;
- [V-RI] also says virtual WANs with custom route tables cannot use routing
  intent. Test a mixed-model virtual WAN before relying on it (see
  [conflicts](#source-conflicts-and-unchecked-items)).

| Model | Fits when | Gives up |
| --- | --- | --- |
| Secured hub with routing intent | Traffic must be inspected by a firewall or NVA. Segmentation is then enforced by firewall rules and spoke network security groups. | Custom route tables on that hub. |
| Custom route tables | Segments must be isolated by routing and central inspection through routing intent is not required. | Routing intent on that hub. |

Routing intent behaviour:

- Enabling routing intent affects which prefixes are advertised to on-premises
  ([V-RI]). Review on-premises route filters and test advertisements before and
  after the change.
- Where some hubs have no routing intent, their connections must propagate to
  the `defaultRouteTable` of each hub that has it. Otherwise connections on the
  secured hub cannot send packets to the non-secured hub ([V-RI]).
- A hub has at most two routing policies, each with one next hop ([V-ARCH]).
- The private traffic policy matches only RFC 1918 ranges by default. Add other
  private ranges explicitly ([V-ARCH]).
- A secured hub firewall is shared by every spoke and branch ([V-ARCH]). A hub
  can host only one integrated NVA ([V-ARCH]).
- Changes to `defaultRouteTable` are irreversible, and removing routing intent
  does not restore the previous configuration. Microsoft recommends saving a
  copy of gateways, connections and route tables first ([V-RI]).
- Routing intent is not available in Azure operated by 21Vianet. Azure
  Government has limited NVA support and no SaaS option ([V-RI]).
- Forced tunnel mode does not support DNAT and can cause asymmetric routing
  ([V-ARCH]). It became generally available for Azure Firewall in November 2025
  and for NGFW NVAs and SaaS in May 2026 ([V-NEW]).
- By default, on-premises traffic to private endpoints bypasses the routing
  intent next hop. This causes asymmetric routing, which can lead to loss of
  connectivity ([V-RI]). This design therefore requires route table network
  policies to be enabled on private endpoint subnets.
- ExpressRoute-to-ExpressRoute transit through the hub firewall needs a support
  case and is not compatible with ExpressRoute Global Reach ([V-RI]).
- Spoke route tables need "Propagate gateway routes" set to Yes ([V-RI]).
- Among NVAs, only `checkpoint`, `fortinet-ngfw`, `fortinet-ngfw-and-sdwan` and
  `cisco-tdv-vwan-nva` can be the next hop. Palo Alto Cloud NGFW can be the next
  hop as SaaS ([V-RI]).
- IPsec over ExpressRoute works with routing intent if Azure Firewall allows
  traffic between the VPN tunnel endpoints. The maximum is 1 Gbps per tunnel
  ([V-RI]).

Known issues with Storage public endpoints in the same region ([V-NEW]):

- from virtual networks, the issue affects routing to a security appliance
  deployed in another Virtual WAN spoke. An appliance in the hub is a
  mitigation;
- from on-premises, traffic bypasses security appliances in the hub or a spoke.
  When both private and internet routing policies are used, ExpressRoute
  connections cannot reach storage account public IP addresses.

Microsoft also gives Private Link as a mitigation ([V-NEW]).

### Limits and capacity

Documented limits as checked; confirm them again before design.

| Item | Limit or behaviour | Source |
| --- | --- | --- |
| Hub router default | 2 routing infrastructure units: 3 Gbps aggregate and 2,000 connected VMs. 3 units also give 3 Gbps. | [V-HUB] |
| Hub router maximum | 50 units: 50 Gbps and 50,000 VMs | [V-HUB] |
| Single TCP flow | Performance degrades above 1.5 Gbps | [V-HUB] |
| Routes per hub | 10,000 | [V-HUB] |
| VPN branch connections per hub | 1,000 | [V-LIM] |
| Site-to-site VPN gateway; ExpressRoute gateway | 20 Gbps aggregate each | [V-LIM] |
| User VPN users per hub | 100,000 | [V-LIM] |
| Virtual network connections per hub without routing intent | 500 minus the number of hubs in the virtual WAN | [V-LIM] |
| Virtual network address spaces per hub with private routing intent | 600, not adjustable. Microsoft recommends adding a hub above 540. | [V-RI] |
| Private endpoints per hub | 4,000, not adjustable | [V-PL] |
| ExpressRoute circuits per hub | 8 across peering locations; 4 in the same location | [V-ER] |
| Scale units | ExpressRoute: 2 Gbps each, up to 10. VPN: 500 Mbps each. | [V-ER], [V-FAQ] |

Scaling behaviour: the hub router autoscales on spoke VMs and processed data,
but not instantly; it can take up to 25 minutes. Set the minimum units to match
the workload, because autoscale never goes below it ([V-HUB]). Router
autoscaling can also affect connectivity to private endpoints ([V-HUB]).
Changing
ExpressRoute gateway scale units can cause TCP reconnects and affect private
endpoints ([V-FAQ]), so Microsoft recommends scaling ahead of demand ([V-PL]).
For user VPN gateway changes, plan for downtime ([V-FAQ]). Treat gateway sizing
as a manual task (see [conflicts](#source-conflicts-and-unchecked-items)).

### Zones and regional resilience

- Hub services other than Azure Firewall are deployed across availability zones
  automatically where the region supports them ([V-FAQ]).
- An existing firewall cannot be made zonal; delete and redeploy it. If a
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
- For user VPN, Microsoft recommends the global profile and an address pool of
  double the expected user count ([V-WAF]).
- Hub routing infrastructure has a 99.95% SLA; component SLAs are separate
  ([V-WAF], [V-FAQ]). The SLA document was not checked, and this figure is not
  a platform service level.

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
- User VPN supports certificate, RADIUS and Microsoft Entra ID authentication;
  Entra ID needs OpenVPN. Microsoft recommends Entra ID with Conditional Access
  and multifactor authentication, managed identities for pipelines, and custom
  roles where Network Contributor is too broad ([V-SEC]).
- For user VPN with Entra ID, use the Microsoft-registered Azure VPN Client app
  ([V-SEC]).
- ExpressRoute private peering is not encrypted by default ([V-ARCH]).
  Microsoft recommends IPsec over ExpressRoute where encryption is needed
  ([V-SEC]). If the same prefixes are advertised on both paths, Azure uses
  ExpressRoute without VPN protection ([V-ENC]). With routing intent, the
  firewall rule and per-tunnel limit under
  [routing intent behaviour](#routing-and-segmentation-choose-per-hub) apply.
- Microsoft recommends keeping pre-shared keys and certificates in Key Vault
  ([V-SEC]; see the
  [secrets platform](../security/secrets-key-management-platform.md)), avoiding
  DES, 3DES and MD5 ([V-WAF]), and using virtual network flow logs, not NSG
  flow logs, which retire on 30 September 2027 ([V-SEC]).

### Monitoring and alerts

Resource logs are not collected until you create a diagnostic setting. Network
Insights gives a topology view ([V-MON]).

| Signal | Content | Source |
| --- | --- | --- |
| Hub metrics | `BgpPeerStatus`, `CountOfRoutesAdvertisedToPeer`, `CountOfRoutesLearnedFromPeer`, `RoutingInfrastructureUnits`, `SpokeVMUtilization`, `VirtualHubDataProcessed` | [V-REF] |
| VPN logs | Gateway, IKE, Route and Tunnel diagnostic logs for site-to-site; Gateway, IKE and P2S for user VPN | [V-REF] |

Behaviour: with routing intent, the hub router metric misses flows that go
through the firewall instead ([V-REF]).

Microsoft's suggested alerts, with thresholds for the adopter to confirm:

- site-to-site: packet drops above 0, BGP peer status below 1, routes advertised
  or learned equal to 0, and gateway and tunnel bandwidth ([V-MON]);
- ExpressRoute: CPU above 80%; advertised routes above 950, against a limit of
  1,000 ([V-MON]);
- user VPN: connection count, and route count near the limit (IKEv2 255, OpenVPN
  1,000) ([V-MON]);
- firewall: SNAT port utilisation above 95% ([V-MON]);
- Resource Health on virtual hubs, VPN, ExpressRoute and user VPN gateways, and
  Azure Firewall ([V-MON]);
- gateway utilisation: alert at 70% and resize when sustained above 80%
  ([V-WAF]).

Known issue: activity log and resource change history are incomplete, with no
mitigation ([V-NEW]). Do not rely on them as the only audit record; keep change
records in your deployment pipeline.

### Cost drivers

No prices are given and the pricing page was not checked.

- Meters include deployment hours, scale units, connection units, data
  processed, routing infrastructure units, firewall and hub-to-hub transfer
  ([V-ARCH]).
- Hub pricing applies even with no gateways ([V-HUB]). Basic hubs have no base
  fee or data processing fee ([V-PRICE]).
- Virtual network connections incur peering charges, at global peering rates
  across regions ([V-ABOUT]). Hubs with a route map incur extra cost
  ([V-NEW]).
- Microsoft suggests direct spoke peering for high-volume flows to avoid hub
  processing ([V-WAF]). That path also bypasses hub inspection; record it as a
  security exception.

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Connectivity subscription, resource groups, state | Enterprise supplies scope; platform manages shared resources. | [Composition scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md); no deployment. |
| Identity | Management roles and user VPN sign-in | Identity team supplies access; platform reviews roles. See [identity platform](../security/platform-identity-access.md). | Assignments unverified. |
| Networking | Address plan, DNS, branches, circuits | Network team reserves space; consumers approve flows. See [hybrid connectivity](hybrid-connectivity-platform.md) and [inspection](network-security-inspection-platform.md). | Reachability evidence missing. |
| Governance | GR-001 to GR-003, policy scopes, exceptions | Governance and security owners review. | No Virtual WAN controls. |
| Monitoring | Diagnostic settings, alerts, incidents | Operations supplies workspace and routing; platform owns hub alerts. | See [central monitoring](../../patterns/management/central-monitoring.md); not integrated. |

## Technical design and decisions

All decisions are recommendations for review. No ADR records a Virtual WAN
choice. [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md)
(Recommended, not Accepted) proposes hub-spoke as the default and does not
decide between self-managed and Virtual WAN hubs. Choosing Virtual WAN needs
its own ADR.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| VWAN-DEC-001 | VWAN-REQ-001 | Standard Virtual WAN where the applicability tests above are met. Less hub operation; less routing control. | Recommended; [V-CAF], [V-WAF], [V-ARCH]. | Network and architecture owners. |
| VWAN-DEC-002 | VWAN-REQ-002 | Choose routing intent or custom route tables for each hub before onboarding. This design leans to a secured hub with routing intent where central inspection is required, on all hubs where inter-hub traffic must be inspected. Gives up custom route tables and adds the [constraints above](#routing-and-segmentation-choose-per-hub). | Recommended; [V-RI], [V-SEC]. Adopter input. | Network and security owners. |
| VWAN-DEC-003 | VWAN-REQ-003 | Scoped roles, Entra ID user VPN and IPsec where transport must be encrypted. Encryption adds setup and a routing risk; with routing intent it also needs a firewall rule and is limited to 1 Gbps per tunnel. | Recommended; GR-002, [V-SEC], [V-ENC]. | Security owner. |
| VWAN-DEC-004 | VWAN-REQ-004 | Hubs in two regions where region loss must be survived; tested VPN backup for ExpressRoute. Adds cost and operation. | Recommended; [V-WAF], [V-DR]. | Network owner. |
| VWAN-DEC-005 | VWAN-REQ-005 | Set minimum router units and gateway scale units ahead of demand; add hubs before per-hub limits. Headroom costs money. | Recommended; [V-HUB], [V-RI]. | Network and FinOps owners. |

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact |
| --- | --- | --- | --- |
| [Self-managed hub-spoke](hub-spoke-platform.md) | VWAN-DEC-001 | IPv6, fine routing control, few tunnels. | More hubs, peerings and routes to operate. |
| Basic Virtual WAN | VWAN-DEC-001 | Site-to-site VPN only, non-production. | No ExpressRoute, user VPN or firewall. |
| Single-region hub | VWAN-DEC-004 | Region loss is an accepted risk. | Lower cost; no regional recovery. |

## Security and threat model

Assets are routes, hub and gateway configuration, keys and certificates,
management permissions and traffic in transit. Trust boundaries are
operator-to-management, branch or user to hub, hub to spoke and hub to hub. No
formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| VWAN-THR-001: unintended lateral or egress path | VWAN-REQ-002, GR-001 | Routing model per hub, firewall policy and spoke network security groups; network and security owners. | Allowed, denied and bypass tests missing, including Storage and direct peering. | Unaccepted. |
| VWAN-THR-002: traffic read in transit over ExpressRoute | VWAN-REQ-003, GR-002 | IPsec over ExpressRoute and distinct prefixes where required. | Path verification missing. | Unaccepted. |
| VWAN-THR-003: privileged change or over-broad role | VWAN-REQ-003 | Scoped roles; do not use the sample reader role; pipeline change records. | Access review missing. | Platform audit history is incomplete. |
| VWAN-THR-004: denial of service against hub public IPs | VWAN-REQ-004 | DDoS Network and IP Protection cannot cover them. Place internet ingress in protected spoke virtual networks. | See [DDoS design](ddos-protection-platform.md); untested. | Adopter risk owner must accept or choose another topology. |
| VWAN-THR-005: hub failure or saturation | VWAN-REQ-004, 005 | Regions, backup paths, capacity alerts. | Failover and load tests missing. | Unaccepted. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies or gap |
| --- | --- | --- | --- |
| VWAN-REQ-001–003 | [VNet component](../../patterns/networking/virtual-network.md), buildable | Spoke virtual network only. | Hub connection is not part of the module. |
| VWAN-REQ-001–005 | No Virtual WAN pattern | Whole platform. | Pattern, module and controls needed. |

## Well-Architected Framework and evidence

Microsoft publishes a
[service guide for Virtual WAN and VPN Gateway][V-WAF]. This assessment is a
design lens, not certification.

| Pillar | Requirement and decision IDs | Guidance summary | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | VWAN-REQ-004; DEC-004 | Review limits and known issues, analyse failure modes, use multi-region hubs and VPN backup, test failover ([V-WAF]). | Targets and exercises missing. |
| Security | VWAN-REQ-002, 003; DEC-002, 003 | Segmentation, private endpoints, DDoS on spokes, Entra ID, strong IPsec ([V-WAF]). | Route-table segmentation conflicts with routing intent. |
| Cost Optimization | VWAN-REQ-005; DEC-005 | Model fixed and variable cost, set budgets and tags, right-size units ([V-WAF]). | Budget and prices not established. |
| Operational Excellence | VWAN-REQ-004; DEC-001 | Modular infrastructure as code, gated pipelines, progressive rollout, rollback ([V-WAF]). | No implementation or runbook. |
| Performance Efficiency | VWAN-REQ-005; DEC-005 | Capacity planning, hub placement, more hubs beyond limits, GCMAES256, hub routing preference ([V-WAF]). | Performance tests missing. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check address overlap, limits and routing model; create the connection. | Supply address space, flows, owners and test clients. | Runbook missing. |
| Operations | Alerts, capacity, maintenance windows and incidents. | Report impact; validate workload recovery. | Support hours TBD. |
| Change and transition | Save configuration, stage changes hub by hub, define stop conditions. | Test paths after change. | Routing intent changes cannot be rolled back automatically. |
| Exceptions and deprecation | Record approver, expiry and compensating controls. | Accept risk through the accountable authority. | None approved. |
| Offboarding | Remove connection, access and routes. | Confirm dependencies are gone. | Evidence TBD. |

Operational facts:

- Maintenance windows cover the hub router and the site-to-site, user VPN and
  ExpressRoute gateways, with a minimum of 5 hours ([V-MAINT]).
- Creating a hub takes 5 to 7 minutes, or about 30 minutes with a gateway
  ([V-HUB]).
- Update spoke virtual network address spaces one at a time ([V-NEW]).
- The portal cannot update connection routing when the hub and gateway are in
  different resource groups; use Terraform, CLI, PowerShell or REST ([V-NEW]).
- Microsoft recommends infrastructure as code, phased rollout and versioned
  rollback ([V-WAF]). This repository uses Terraform.

Retirements and changes to check: the Azure VPN Client for Linux preview was due
to retire on 31 August 2026; VMware SD-WAN is now Arista VeloCloud and new
deployments on the older version were to be blocked from July 2026; Azure
Virtual Network Manager integration and connection policies were in preview in
March 2026 ([V-NEW]). FastPath is enabled by default for ExpressRoute Direct
with at least 5 scale units ([V-ER]). ExpressRoute ECMP is not enabled by
default; creating a route map upgrades the hub and enables it ([V-NEW]).

## Deployment and guardrails

No Virtual WAN module, deployment root or Terragrunt unit exists. Cross-domain
composition belongs only in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
which is a scaffold. State ownership, locking and backup are adopter inputs.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, gap and owner |
| --- | --- | --- | --- | --- |
| VWAN-REQ-002, GR-001 | None for Virtual WAN | None | Built-in "Virtual Hubs should be protected with Azure Firewall" ([V-POL]); not assigned. | Manual route and flow review; policy and network owners. |
| VWAN-REQ-003, GR-002 | None | None | None | Verify actual path encryption; security owner. |
| VWAN-REQ-003, GR-003 | None | None | None | Tag controls for Virtual WAN resources needed; policy owner. |

Existing virtual network controls apply to spoke virtual networks only; see the
[VNet pattern](../../patterns/networking/virtual-network.md#guardrail-lifecycle-mapping).

## Source conflicts and unchecked items

| Topic | Conflict | Treatment here |
| --- | --- | --- |
| Mixed routing models | The [V-RI] prerequisite is per hub (no custom route tables on the hub); its known limitations exclude virtual WANs with custom route tables. | Unresolved; test before relying on mixed hubs. |
| Firewall zones | [V-FAQ] says delete and redeploy to make a firewall zonal; [V-FWREL] says Azure is migrating nonzonal firewalls and does not mention secured hubs. | Check the deployed firewall's zones. |
| User VPN maximum throughput | [V-LIM] and [V-FAQ] say 200 Gbps; the [V-FAQ] table shows 200 scale units as 100 Gbps. | No maximum stated; confirm with Microsoft. |
| User VPN instances | [V-DR] says scale units 1 to 20 deploy one instance; [V-FAQ] says two. | Unresolved. |
| VPN per-tunnel throughput | [V-LIM] says 1 Gbps; the [V-FAQ] table reaches 2,300 Mbps at 20 scale units. | Test before relying on a figure. |
| Firewall SNAT | [V-MON] suggests NAT Gateway; [V-ARCH] says it is unsupported in a hub. | Follow [V-ARCH]. |
| Gateway autoscaling | [V-WAF] says gateways do not scale automatically and also lists gateway autoscaling. | Size gateways manually. |
| Metric names | [V-ARCH] and [V-WAF] use names absent from the [V-REF] hub list. | Use [V-REF] names. |
| Zone-redundant VPN gateway | [V-WAF] advises a zone-redundant SKU and links the virtual network gateway article; [V-FAQ] says hub gateways are zonal automatically. | Our reading: the advice does not apply to hub gateways. |

Not checked: SLA document, pricing page, regional availability, NVA hub page,
Insights page, user VPN Entra ID setup, other Azure Policy built-in definitions, route
map limits, firewall limits and performance, the Cloud Adoption Framework
Virtual WAN topology page, a reliability guide (the expected address returned
404), and whether network security groups or user-defined routes can be applied
inside a hub.

## Promotion gates and acceptance

These are example gates; the repository owner agrees decision rights.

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
- [ ] Choose the routing model for each hub and record it.
- [ ] Recheck limits, regional availability and the conflicts above.
- [ ] Accept or reject the unprotected hub public IP risk.
- [ ] Test permitted and denied paths, failover and capacity in an authorised environment.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| VWAN-OPEN-001 | VWAN-REQ-001–005 | Requirements, targets, contract and requirement register missing. | Network and repository owners | Dated agreement. | Open |
| VWAN-OPEN-002 | VWAN-DEC-001, 002 | No ADR for Virtual WAN or routing model. | Architecture owner | Recorded decision. | Open |
| VWAN-OPEN-003 | VWAN-REQ-001–005 | No pattern, Terraform, controls or runbook. | Engineering and policy owners | Tested revision. | Open |
| VWAN-OPEN-004 | VWAN-THR-004 | Hub public IPs outside DDoS Protection tiers. | Security and risk owners | Risk acceptance. | Open |
| VWAN-OPEN-005 | VWAN-SRC-003 | Source conflicts and unchecked items. | Evidence verifier | Recheck before use. | Open |

## Related artefacts and sources

- [Hub-and-spoke platform](hub-spoke-platform.md),
  [DDoS Protection platform](ddos-protection-platform.md),
  [hybrid connectivity](hybrid-connectivity-platform.md),
  [network security and inspection](network-security-inspection-platform.md),
  [private connectivity](private-service-connectivity-platform.md).
- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md);
  [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).

Microsoft Learn, checked 2026-12-08:

- [V-ABOUT] — Virtual WAN overview
- [V-FAQ] — FAQ
- [V-HUB] — hub settings
- [V-GW] — gateway settings
- [V-ER] — ExpressRoute in Virtual WAN
- [V-RI] — routing intent and policies
- [V-RBAC] — roles and permissions
- [V-MON] — monitoring
- [V-REF] — monitoring data reference
- [V-NEW] — what's new and known issues
- [V-DR] — disaster recovery design
- [V-SEC] — secure Virtual WAN
- [V-PRICE] — pricing concepts
- [V-PL] — Private Link with Virtual WAN
- [V-MAINT] — customer-controlled maintenance
- [V-ENC] — VPN over ExpressRoute
- [V-ARCH] — hub-spoke architecture with Virtual WAN
- [V-WAF] — Well-Architected service guide
- [V-CAF] — Cloud Adoption Framework network topology
- [V-LIM] — service limits
- [V-BAS] — Azure Bastion FAQ
- [V-FWREL] — reliability in Azure Firewall
- [V-POL] — networking built-in policy reference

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
