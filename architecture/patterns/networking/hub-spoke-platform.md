---
type: pattern
maturity: guidance
sources_checked: '2026-12-10'
review_by: 2027-06-08
---

# Hub-spoke platform: one regional hub and peered spokes

Guidance, version 0.1, 2026-12-10. Owner role: network owner. The reference landing zone root composes the VNets and peerings. Its test kit passed one Azure test run on 2026-12-11 ([evidence](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)), which sent no traffic and built no route table, firewall or DNS design (Gaps and limits).
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended, not Accepted, so the topology is not yet an approved decision.

Terms. A **VNet** is a virtual network. A **hub** is the VNet that holds shared network services. A **spoke** is a consumer's VNet.
A **peering** is a direct link between two VNets. An **NSG** is a network security group, a set of allow and deny rules.
The **flow matrix** is the approved list of traffic flows. **GR-001** is the guardrail that checks each subnet has an NSG and has default outbound access off.

**Read first: what you can lose.** This pattern stores no data. It can cut traffic or open paths, and some choices are hard to undo.

- Deleting a peering stops traffic between the two networks at once. Recreate both directions to restore it.
- Address ranges that overlap cannot be peered. Changing the address space of a peered network needs a sync on each remote peering. The detail is in [Change the address space of a peered network](../../runbooks/hub-spoke-platform.md#change-the-address-space-of-a-peered-network).
- A wrong route table can drop traffic or bypass inspection. A route with next hop type `Internet` breaks in a private subnet.
- Peered networks are open to each other by default. Until you add deny rules, every port is reachable.
- Two Terraform states that manage one peering or route table can overwrite each other.

## Use this pattern?

You get a design for one hub VNet in one region, peered with consumer spoke VNets. Each VNet is built with the
[VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md). The platform is composed in
`infra/terraform/environments/reference-landing-zone/`, which builds the hub, the spokes and both directions of each peering. No new module is planned.
Route tables, rules, flow logs and alerts have no code yet, so you create them by hand or with code you write.

You do not get a firewall, a gateway, DNS, private endpoints or a NAT gateway. The firewall belongs to the Network security and inspection row.
The gateway belongs to the Hybrid connectivity row. DNS belongs to the Private connectivity row. This pattern leaves a place for each. It creates no reserved subnet, such as GatewaySubnet or AzureFirewallSubnet.

Use it when several separately managed networks need the same shared services and one team can run them. See the
[reference architecture](../../reference-architectures/networking/hub-spoke-platform.md) and the
[networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Networks share nothing | You pay for a hub and its owner for no gain | Isolated VNets from the [VNet pattern](virtual-network.md) |
| You want Microsoft to run the hub | This pattern is a customer-managed hub | [Virtual WAN](../../reference-architectures/networking/virtual-wan-platform.md) |
| Workloads run in more than one region | One hub serves one region | One hub per region, plus a separate recovery design |

Main costs are peering data, hub services, public IP addresses, flow logs, log ingestion, test clients (virtual machines),
DDoS Protection if you choose it (a fixed charge, unverified here) and the Network Watcher connection monitor. Prices are not given here.

### What you supply

The landing zone root takes the VNet and peering inputs. The rest are for the manual steps. Only the landing zone root has been applied in Azure, by the test run above.

| Input | What to give | From |
| --- | --- | --- |
| Region | One approved region for the hub and its spokes | Network owner |
| Address plan | One range for the hub and one for each spoke, with spare space. Never commit real ranges | Network owner |
| Subnets | Prefixes inside each range, with a network security group ID for each non-reserved subnet | Network owner |
| Flow matrix | Approved flows, both directions, with owners | Security and spoke owners |
| Peering settings | Forwarded traffic and gateway transit, off by default. The input names `peering_allow_forwarded_traffic` and `peering_allow_gateway_transit` are adopter inputs, not Terraform variables | Network owner |
| Egress method | How traffic leaves Azure for each subnet that needs it: hub firewall or appliance, NAT gateway on the spoke subnet, or another recorded path | Network and security owners |
| Route tables | When a path runs through a hub firewall or appliance: one owner and one state for each, and the next hop for each path | Network owner |
| DNS design | How spokes resolve names in other networks. Record at least each name, where it is hosted, the resolver each spoke uses and the zone owner | Network and spoke owners |
| Tags | `cost_centre`, `owner`, `environment`, `data_classification` values | Governance owner |
| Intervals and alerts | Drift, peering check, recovery rehearsal, cost review, action group | Operations owner |
| Budget and cost allocation rule | A budget for the hub and a rule that allocates hub charges to spokes | Governance owner |
| DDoS Protection decision | Whether DDoS Protection covers the hub VNet, with the reason | Security owner |
| Peering deployer identity | A member of the network operator group, with least privilege and separate from spoke owners | Identity owner |
| State backend | Protected remote backend. One state for each peering and route table, once code manages them | Platform owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Address ranges | An overlapping range cannot be peered. Later resizing has limits | Record the plan and check overlap with connected and planned networks in step 2. For resizing, read [Change the address space of a peered network](../../runbooks/hub-spoke-platform.md#change-the-address-space-of-a-peered-network) |
| Private subnets | Existing virtual machines lose outbound access until an explicit method exists | Read the [VNet pattern](virtual-network.md#default-outbound-access) before applying to a subnet in use |
| Egress method | A hub firewall gives central control but is a shared cost and a shared dependency. A NAT gateway gives stable outbound addresses with no filtering by destination. Without an explicit method, a subnet with default outbound access off has no outbound path | Record one method and its owner for each subnet that needs outbound access. Route through the approved firewall or appliance unless the design records another path (VNET-STD-006) |
| Spoke-to-spoke method | A direct peering bypasses the hub and any inspection | Record the method for each spoke. Default is no path |
| Forwarded traffic and gateway transit | Both widen what can cross a peering | Leave off unless a recorded path needs them |
| Deleting a peering | Traffic between the networks stops at once | Get approval and follow [Remove a spoke](../../runbooks/hub-spoke-platform.md#remove-a-spoke) |

Data loss: none found. This pattern creates no storage, database or key. Flow log data sits in a storage account you choose and keeps the retention you set.

Unresolved inputs. These are open questions. This pattern does not answer them.

- Whether Network Watcher connection tests work from subnets that have default outbound access off.
- Who owns the evidence listed under "Evidence to keep" in the runbook, and how long it is kept.
- Decided (2026-12-10): peerings are made before route tables. Until the firewall routes exist, peered hub subnets are reachable directly from a spoke. Place no workload in a spoke until the route check in build step 9 passes, so the window holds no traffic.
- Decided (2026-12-10): the deny rules cover inbound and outbound traffic on each network security group. Peering opens both directions and outbound is allowed by default, so an inbound-only rule depends on the other owner's rules. Deny both directions, then allow only the approved flows.
- GatewaySubnet and AzureFirewallSubnet size. The Microsoft Learn hub-spoke page says at least /26 (checked 2026-12-10). The VPN Gateway page is reported to say /27 is the minimum for non-Basic SKUs, which is not source-checked here. The gateway row decides.

## Logical diagram

Hub-spoke platform, logical view. Guidance, version 0.1, owner: network owner.
Source: [hub-spoke-platform-logical.mmd](../../diagrams/hub-spoke-platform-logical.mmd).

```mermaid
flowchart LR
  operator["External: network operator"]
  owners["External: spoke owners"]
  onprem["Follow-up row: on-premises network"]
  internet["External: internet"]
  logs["External: storage account for flow logs"]
  workspace["External: central log workspace"]
  subgraph region["Boundary: one Azure region"]
    subgraph hub["Network boundary: hub VNet (network owner)"]
      hubsubnets["Created: hub subnets with NSGs"]
      fw["Follow-up row: firewall or appliance"]
      gw["Follow-up row: gateway"]
      dns["Follow-up row: DNS forwarder"]
    end
    subgraph spokea["Network boundary: spoke A VNet (consumer)"]
      subneta["Created: spoke A subnets with NSGs and route table"]
    end
    subgraph spokeb["Network boundary: spoke B VNet (consumer)"]
      subnetb["Created: spoke B subnets with NSGs and route table"]
    end
  end
  subneta <-->|"Created: peering, both directions"| hubsubnets
  subnetb <-->|"Created: peering, both directions"| hubsubnets
  subneta -.->|"Optional: route to hub"| fw
  subnetb -.->|"Optional: route to hub"| fw
  subneta -.->|"Optional: direct peering, approved flow only"| subnetb
  fw -.->|"Optional: egress"| internet
  gw -.->|"Optional: hybrid connection"| onprem
  subneta -.->|"Optional: name lookup"| dns
  hubsubnets -->|"flow logs"| logs
  hubsubnets -->|"hub VNet diagnostic settings"| workspace
  subneta -->|"flow logs"| logs
  subnetb -->|"flow logs"| logs
  operator -->|"change peerings, routes and rules"| hub
  owners -->|"request onboarding and approve flows"| operator
```

Legend: "Created" is what this pattern describes building. "Follow-up row" is out of scope and owned by another register row.
"Optional" is a dashed line. "External" sits outside the platform. Boxes with "boundary" are trust or network boundaries.
A diagram is not evidence that anything exists.

In words: two spoke VNets each peer with one regional hub. Optional routes send spoke traffic to a hub firewall. A spoke-to-spoke peering exists only for an approved flow.

## Assumptions, dependencies and constraints

The network owner can reserve non-overlapping address space, and a team can run the shared hub. Microsoft Learn links here were checked against the pages on 2026-12-10, except the points marked unverified.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| Resource groups, subscriptions, quotas and names | Platform owner | You can create a VNet in each target group |
| Address plan and flow matrix | Network and security owners | Both are written and approved, with no overlap |
| Protected remote state, one state for each peering | Platform owner | `terraform init` uses the remote backend. It worked if no local state file appears |
| Alerts, workspace and action group | Operations owner | An alert rule exists and notifies a named owner |
| Firewall, gateway, DNS | Other register rows | Each path that needs one has a recorded owner |

## Build it

No step was tested. Commands are unverified. Never commit credentials, state, plans or real addresses.
Save each plan to a file, check that file and apply that file. Reject a plan that deletes a peering, route table or VNet unless the change record says so.

1. Name the network owner, each spoke owner and each approver. It worked if the record holds a name for each role. If not, stop.
2. Record the address plan, the flow matrix, the region and the egress method. Check for overlap here. This pattern builds one hub in one region. If the plan lists more than one region, stop, because more than one region needs a separate design. It worked if no range overlaps another range, a connected network or a planned one, free space remains and the plan names one region with one hub. If not, return the plan to the network owner.
3. Create the hub VNet and its subnets with the VNet module, with a network security group on each non-reserved subnet. Put only shared network services in the hub. It worked if the plan passes the VNet checks and the subnets exist. If not, fix the plan and do not apply it.
4. For each spoke, complete steps 1 and 2 of [Add a spoke](../../runbooks/hub-spoke-platform.md#add-a-spoke) (onboarding record, then address, peering count and route limit checks). Then create the spoke VNet the same way as the hub, in the hub's region. Steps 5 to 11 below do the rest of the per-spoke work, so do not repeat it from Add a spoke. It worked if each spoke has an approved onboarding record with the limits read from the current Azure limits page, and each plan passes the VNet checks. If not, fix the plan and do not apply it.
5. Limit write access on the hub, peerings, route tables, route table associations, deny rules and the network security groups on peered subnets to the network operator group. Do this before you create peerings and route tables, so the limit is in place when they exist. Where a resource does not exist yet, limit its resource group, and check the resource again after steps 8 and 9. It worked if a spoke owner's write to each of these is refused. If not, tell the security owner, who owns the open risk in HUB-STD-012.
6. Add the deny rules for peered traffic outside the flow matrix first, then the allow rules from the flow matrix. Give each deny rule a higher priority than the default allow rules, and each allow rule a higher priority than the deny rule it carves out of. Do not use the `VirtualNetwork` tag alone as the source or destination of a deny rule, because it can also block traffic inside a spoke. Use the peered address ranges, or put an allow rule for the spoke's own range at a higher priority. The tag's reach over peered ranges is unverified here. It worked if each group lists the deny rule with a higher priority than the default allow rules, and two subnets in one spoke can still reach each other. If not, correct the order before you peer.
7. Turn on virtual network flow logs on each VNet, diagnostic settings on the hub VNet that send to the central workspace, and activity log alerts for peering, route table and group changes. Do this before any spoke connects. It worked if a harmless test change to a network security group raises an alert and the flow log setting shows enabled. If not, fix it before step 8.
8. Create each peering in both directions, as a member of the network operator group. Prefer the reference landing zone root, which holds the peerings in code. A peering made by hand needs the same settings: virtual network access allowed (`--allow-vnet-access`, which the Azure CLI defaults to false), and with forwarded traffic and gateway transit off. Do not copy `--allow-forwarded-traffic` from Microsoft's example unless a recorded path needs it. A hub gateway for the spoke needs forwarded traffic allowed, so record that path first. Run `az network vnet peering list --resource-group <resource-group> --vnet-name <vnet-name> --query "[].{name:name, state:peeringState, vnetAccess:allowVirtualNetworkAccess, forwarded:allowForwardedTraffic, gatewayTransit:allowGatewayTransit, remoteGateways:useRemoteGateways}" --output table` on the hub and on each spoke. HUB-STD-007 reads `forwarded` on both sides. HUB-STD-008 reads `gatewayTransit` on the hub's row and `remoteGateways` on the spoke's row. Add each command you ran to the command record. If Terraform manages a peering, name the one state that holds it (HUB-STD-029). It worked if every row shows `Connected`, `vnetAccess` is `True` and the other three are `False` unless a recorded path needs them. If not, check that both directions exist and fix the setting.
9. When a path runs through a hub firewall or appliance built by another row, create each route table with forward and return routes and attach it with the module's `route_table_id`. Name one owner for it, and one state once code manages it. Skip this step if no path needs a route. It worked if the effective routes on a test network interface at each end, in the spoke and in the hub, show the designed next hops for the forward path and the return path. If not, correct the route table and test again.
10. When a spoke needs a name hosted in another network, agree the DNS design. Record at least each name, where it is hosted, the resolver each spoke uses and the zone owner. Skip this step if none does. It worked if each required name resolves to the designed address from a test client in each spoke. If not, check the record against the failing name.
11. Create a connection monitor test group for each approved flow, with an alert on failure, and record the peering check interval from your inputs (HUB-STD-019). It worked if each test shows passing and the interval is recorded. If not, check the peering, rules and routes. Whether Network Watcher tests work from subnets with default outbound access off is an open question, so record any test that cannot run.
12. Record the code and state that rebuild the VNets and peerings, a command record or export for each route table, rule and any peering built by hand, the DDoS Protection decision and the cost allocation rule. It worked if a plan from stored code shows no changes, each hand-built resource matches its record, and a dated DDoS decision and an allocation rule are stored. If not, resolve the difference first.
13. Test one allowed and one denied path. See [Change a peering, route or rule](../../runbooks/hub-spoke-platform.md#change-a-peering-route-or-rule). It worked if the allowed path is reachable and the denied path is blocked. If not, go to [Recover the hub](../../runbooks/hub-spoke-platform.md#recover-the-hub).
14. Rehearse restoration of the hub in a test environment, using steps 3, 4 and 5 of [Recover the hub](../../runbooks/hub-spoke-platform.md#recover-the-hub) and your command record. Write the dated record the runbook describes. It worked if the record shows the hub, peerings and routes rebuilt and each approved path tested. If not, fix the record or the steps and rehearse again.

## Requirement inheritance

Standard: [Hub-spoke platform](../../standards/hub-spoke-platform.md). The hub and every spoke also meet the
[Virtual Network standard](../../standards/virtual-network.md). Its lines still apply. The Reason column cites a VNet line where this pattern relies on one.
Inherited here means a build step or runbook task delivers it, not that it is met. Guardrail coverage is in the
[coverage register](../../standards/all-resources/coverage.yaml). HUB-STD-012 and 016 are Excepted until a person decides (Gaps and limits).

| ID | Disposition | Reason |
| --- | --- | --- |
| HUB-STD-001 | Inherited | Address plan: Build step 2. Overlap with connected networks is VNET-STD-001. |
| HUB-STD-002 | Inherited | Two-way peering: Build step 8. |
| HUB-STD-003 | Inherited | Spoke-to-spoke paths: Build steps 2 and 6. Default is no path. |
| HUB-STD-004 | Inherited | Deny rules: Build step 6. |
| HUB-STD-005 | Inherited | Return routes: Build step 9. It applies when a path runs through a hub firewall or appliance. |
| HUB-STD-006 | Inherited | Name resolution: Build step 10. It applies when a spoke needs a name hosted elsewhere. |
| HUB-STD-007 | Inherited | Forwarded traffic: Build step 8 leaves it off. |
| HUB-STD-008 | Inherited | Gateway transit: Build step 8 leaves it off. |
| HUB-STD-009 | Inherited | Hub contents: Build step 3. |
| HUB-STD-010 | Not applicable | Reserved subnet size: The pattern creates no gateway or firewall. Their rows own the subnet sizes. |
| HUB-STD-011 | Inherited | Spare address space: Build step 2. |
| HUB-STD-012 | Excepted | Write access: Build step 5 sets the limit, but nothing denies removal of a deny rule or detach of a route table. The security owner records the accepted risk with an end date (the person fills the date, not decided here). |
| HUB-STD-013 | Not applicable | One hub per region: one region only. More than one region needs a separate design. See the multi-region row in "Do not use it when". |
| HUB-STD-014 | Inherited | Same-region hub: Build step 4. |
| HUB-STD-015 | Not applicable | Availability zones: The pattern creates no zonal hub service. The firewall and gateway rows own zones. |
| HUB-STD-016 | Excepted | Rebuild from record: VNets, subnets and peerings are Inherited, because the reference landing zone root holds them in code and Build step 12 checks a plan from it. Route tables, and any peering made outside that root, are Excepted, because they are built by hand. The network owner accepts the exception with a replacement date the person supplies (not decided here). Until then a command record or export covers them. |
| HUB-STD-017 | Inherited | Recovery rehearsal: Build step 14 and [Recover the hub](../../runbooks/hub-spoke-platform.md#recover-the-hub), last step. The interval is an input. |
| HUB-STD-018 | Inherited | Change alerts: Build step 7. |
| HUB-STD-019 | Inherited | Peering check: Build step 11 and [Check monitoring](../../runbooks/hub-spoke-platform.md#check-monitoring). |
| HUB-STD-020 | Inherited | Connection monitor: Build step 11 creates one for each approved flow. The Network Watcher row owns the design. |
| HUB-STD-021 | Inherited | Diagnostic logs: Build step 7 covers the hub VNet only. Other rows own the diagnostic settings of the firewall, the gateway and other hub services. |
| HUB-STD-022 | Inherited | DDoS decision: Build step 12. |
| HUB-STD-023 | Inherited | Named owners: Build step 1. |
| HUB-STD-024 | Inherited | Onboarding record: Build step 4, which requires [Add a spoke](../../runbooks/hub-spoke-platform.md#add-a-spoke), step 1, for each spoke. |
| HUB-STD-025 | Inherited | Spoke removal: [Remove a spoke](../../runbooks/hub-spoke-platform.md#remove-a-spoke). |
| HUB-STD-026 | Inherited | Peering limit: Build step 4, which requires Add a spoke, step 2, for each spoke. |
| HUB-STD-027 | Inherited | Route limit: Build step 4, which requires Add a spoke, step 2, for each spoke. |
| HUB-STD-028 | Inherited | Route table owner: Build step 9. It applies when a route table is in use. |
| HUB-STD-029 | Inherited | Peering state: Build step 8 names the one state, and so does Change a peering, route or rule, step 2. It applies when Terraform manages a peering. |
| HUB-STD-030 | Inherited | Change review: Change a peering, route or rule, step 1. |
| HUB-STD-031 | Inherited | Path tests: Build step 13 and Change a peering, route or rule, step 5. |
| HUB-STD-032 | Inherited | Drift review: [Review drift](../../runbooks/hub-spoke-platform.md#review-drift). |
| HUB-STD-033 | Inherited | Cost allocation: Build step 12. |
| HUB-STD-034 | Inherited | Cost review: [Check monitoring](../../runbooks/hub-spoke-platform.md#check-monitoring), last step. |

## Run it

The network operator owns the hub, peerings and route tables, and applies rule changes on peered subnets. Each spoke owner owns its VNet's flow list and workload controls and requests rule changes.
The governance owner owns tag values and cost allocation. Operations owns alerts and recovery rehearsals.

| Alert | Signal | Note |
| --- | --- | --- |
| Peering, route table or group changed | Activity log alert rule. See [Check monitoring](../../runbooks/hub-spoke-platform.md#check-monitoring) | It reports who changed it, not whether it was approved. Compare with the change record |
| Peering not `Connected` | No verified alert signal. Use the manual check in the runbook | Do not assume an alert exists |
| Approved flow fails | Connection monitor created in build step 11 | Cost and design belong to the Network Watcher row |

Changes follow the [runbook](../../runbooks/hub-spoke-platform.md): add or retire a spoke, change a peering, route or rule,
and change an address range. Recovery is in [Recover the hub](../../runbooks/hub-spoke-platform.md#recover-the-hub). It is untested.

## Gaps and limits

- The reference landing zone root composes a hub and spokes and creates the peerings in both directions. Mock-provider tests and OPA controls for HUB-STD-002, 007 and 008 check them at plan time. Nothing has run in Azure, and the OPA controls have only run on hand-written plan fragments. Policy does not check `peeringState` or the reverse direction. There is no Checkov check and no Azure Policy definition for the peerings. Peering route tables, rules, alerts and flow logs have no code.
- GR-001 checks subnet group association and default outbound access only. Nothing checks deny rules, peering, routes or reachability.
- The role limit in build step 5 limits who can write. Writing a spoke subnet also writes its route table association, and no Azure Policy deny exists for a removed deny rule or a detached route table. HUB-STD-012 is Excepted until the security owner records the accepted risk with an end date. A person supplies the date.
- Route tables, and any peering made outside the landing zone root, rely on a command record or export until code exists (HUB-STD-016). HUB-STD-016 is Excepted for them until the network owner accepts this interim control and supplies the date by which code replaces it.
- One Azure test run of the landing zone root passed on 2026-12-11 ([evidence](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)). It did not check route tables, deny rules, DNS or reachability, and it did not follow the runbook. The Microsoft Learn pages cited here were checked on 2026-12-10, but no quoted claim is recorded in `sources/claims/` yet. Azure property names, the HUB-STD-010 subnet size and the DNS statement in HUB-STD-006 are unverified.
- Two Microsoft pages disagree on the route limit per route table. A person records the limit that applies (HUB-STD-027).
- Firewall, gateway, DNS, private endpoints and multi-region recovery are not covered.
- Service targets (availability, latency, recovery time and point) are not set. They are the adopter's inputs.
- Open design questions are listed in the reference architecture's open items.

## Sources

- [Reference architecture](../../reference-architectures/networking/hub-spoke-platform.md),
  [standard](../../standards/hub-spoke-platform.md), [runbook](../../runbooks/hub-spoke-platform.md) and
  [VNet pattern](virtual-network.md).
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended, not Accepted.
- Microsoft Learn, checked against the pages on 2026-12-10: [hub-spoke topology](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke),
  [peering](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview),
  [manage peering](https://learn.microsoft.com/azure/virtual-network/virtual-network-manage-peering),
  [routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview),
  [network security groups](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview),
  [peered address space](https://learn.microsoft.com/azure/virtual-network/update-virtual-network-peering-address-space),
  [Azure subscription and service limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits),
  [Azure Firewall FAQ](https://learn.microsoft.com/azure/firewall/firewall-faq) and
  [Well-Architected guide for virtual networks](https://learn.microsoft.com/azure/well-architected/service-guides/virtual-network).
