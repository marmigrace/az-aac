---
type: pattern
maturity: guidance
sources_checked: '2026-12-10'
review_by: 2027-06-08
---

# Hub-spoke platform: one regional hub and peered spokes

Guidance, version 0.1, 2026-12-10. Owner role: network platform owner. Nothing here has been planned, deployed or tested, and no Terraform composes it yet.

**Read first: what you can lose.** This pattern stores no data. It can cut traffic or open paths, and some choices are hard to undo.

- Deleting a peering stops traffic between the two networks at once. Recreate both directions to restore it.
- Address ranges that overlap cannot be peered. You can resize the address space of a peered network with no downtime on the space already peered, but you must sync each remote peering afterwards. See [Change the address space of a peered network](../../runbooks/hub-spoke-platform.md#change-the-address-space-of-a-peered-network).
- A wrong route table can drop traffic or bypass inspection. A route with next hop type `Internet` breaks in a private subnet.
- Peered networks are open to each other by default. Until you add deny rules, every port is reachable.
- Two Terraform states that manage one peering or route table can overwrite each other.

## Use this pattern?

You get a design for one hub VNet in one region, peered with consumer spoke VNets. Each VNet is built with the
[VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md). The platform is composed in
`infra/terraform/environments/reference-landing-zone/`. That directory is a scaffold and holds no configuration yet. No new module is planned.
Until the composition exists, you create peerings and route tables by hand or with code you write.

You do not get a firewall, a gateway, DNS, private endpoints or a NAT gateway. The firewall belongs to the Network security and inspection row.
The gateway belongs to the Hybrid connectivity row. DNS belongs to the Private connectivity row. This pattern leaves a place for each.

Use it when several separately managed networks need the same shared services and one team can run them. See the
[reference architecture](../../reference-architectures/networking/hub-spoke-platform.md) and the
[networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Networks share nothing | You pay for a hub and its owner for no gain | Isolated VNets from the [VNet pattern](virtual-network.md) |
| You want Microsoft to run the hub | This pattern is a customer-managed hub | [Virtual WAN](../../reference-architectures/networking/virtual-wan-platform.md) |
| Workloads run in more than one region | One hub serves one region | One hub per region, plus a separate recovery design |

Main costs are peering data, hub services, public IP addresses, flow logs and log ingestion. Prices are not given here.

### What you supply

No runnable root exists. These inputs are for the future composition and for the manual steps.

| Input | What to give | From |
| --- | --- | --- |
| Region | One approved region for the hub and its spokes | Network owner |
| Address plan | One range for the hub and one for each spoke, with spare space. Never commit real ranges | Network owner |
| Subnets | Prefixes inside each range, with a network security group ID for each non-reserved subnet | Network owner |
| Flow matrix | Approved flows, both directions, with owners | Security and spoke owners |
| Peering settings | Forwarded traffic and gateway transit, off by default | Network owner |
| Route tables | One owner and one state for each, and the next hop for each path | Network owner |
| DNS design | How spokes resolve names in other networks | Network and service owners |
| Tags | `cost_centre`, `owner`, `environment`, `data_classification` values | Governance owner |
| Intervals and alerts | Drift, peering check, recovery rehearsal, cost review, action group | Operations owner |
| Deployer identity | Not defined here. Use least privilege and separate it from spoke owners | Identity owner |
| State backend | Protected remote backend. One state for each peering and route table | Platform owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Address ranges | A new range that overlaps another cannot be added, and a range you delete must be empty. The resize feature does not support peering with a classic virtual network | Record the plan and check overlap with connected and planned networks before step 2 |
| Private subnets | Existing virtual machines lose outbound access until an explicit method exists | Read the [VNet pattern](virtual-network.md#default-outbound-access) before applying to a subnet in use |
| Spoke-to-spoke method | A direct peering bypasses the hub and any inspection | Record the method for each spoke. Default is no path |
| Forwarded traffic and gateway transit | Both widen what can cross a peering | Leave off unless a recorded path needs them |
| Deleting a peering | Traffic between the networks stops at once | Get approval and follow [Remove a spoke](../../runbooks/hub-spoke-platform.md#remove-a-spoke) |

Data loss: none found. This pattern creates no storage, database or key. Flow log data sits in a storage account you choose and keeps the retention you set.

## Logical diagram

Hub-spoke platform, logical view. Guidance, version 0.1, owner: network platform owner.
Source: [hub-spoke-platform-logical.mmd](../../diagrams/hub-spoke-platform-logical.mmd).

```mermaid
flowchart LR
  operator["External: network operator"]
  owners["External: spoke owners"]
  onprem["Follow-up row: on-premises network"]
  internet["External: internet"]
  logs["External: storage account for flow logs"]
  subgraph region["Boundary: one Azure region"]
    subgraph hub["Network boundary: hub VNet (platform team)"]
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

1. Name the hub owner, each spoke owner and each approver. It worked if the record holds a name for each role.
2. Record the address plan and the flow matrix. It worked if no range overlaps another range, a connected network or a planned one, and free space remains.
3. Create the hub VNet and its subnets with the VNet module, with a network security group on each non-reserved subnet. Put only shared network services in the hub. It worked if the plan passes the VNet checks and the subnets exist.
4. Create each spoke VNet the same way, in the hub's region. It worked if each plan passes the VNet checks.
5. Add the allow rules from the flow matrix, then deny rules for peered traffic outside it. It worked if each group lists the deny rule with a higher priority than the default allow rules.
6. Create each peering in both directions, with virtual network access allowed (`--allow-vnet-access`, which the Azure CLI defaults to false), and with forwarded traffic and gateway transit off. Do not copy `--allow-forwarded-traffic` from Microsoft's example unless a recorded path needs it. A hub gateway for the spoke needs forwarded traffic allowed, so record that path first. Run `az network vnet peering list --resource-group <resource-group> --vnet-name <vnet-name> --query "[].{name:name, state:peeringState, vnetAccess:allowVirtualNetworkAccess}" --output table` on each side. It worked if every row shows `Connected` and `vnetAccess` is `True`.
7. Create each route table with forward and return routes and attach it with the module's `route_table_id`. Name one owner and one state for it. It worked if the effective routes on a test network interface show the designed next hops.
8. Agree the DNS design. It worked if each required name resolves to the designed address from a test client in each spoke.
9. Limit write access on the hub, peerings and route tables to the network operator group. It worked if a spoke owner's write is refused.
10. Turn on flow logs on each VNet, activity log alerts for peering, route table and group changes, a peering check and any connection monitors. It worked if a test change raises an alert and flow records arrive.
11. Record the code and state that rebuild the hub, the DDoS Protection decision and the cost allocation rule. It worked if a plan from stored code shows no changes.
12. Test one allowed and one denied path. See [Change a peering, route or rule](../../runbooks/hub-spoke-platform.md#change-a-peering-route-or-rule). It worked if the allowed path is reachable and the denied path is blocked.

## Requirement inheritance

Standard: [Hub-spoke platform](../../standards/hub-spoke-platform.md). The hub and every spoke also meet the
[Virtual Network standard](../../standards/virtual-network.md). Its lines still apply and are not listed here.
Inherited here means a build step or runbook task delivers it, not that it is met. Guardrail coverage is in the
[coverage register](../../standards/all-resources/coverage.yaml). Nothing is excepted or not followed.

| ID | Disposition | Reason |
| --- | --- | --- |
| HUB-STD-001 | Inherited | Build step 2. |
| HUB-STD-002 | Inherited | Build step 6. |
| HUB-STD-003 | Inherited | Build steps 2 and 5. Default is no path. |
| HUB-STD-004 | Inherited | Build step 5. |
| HUB-STD-005 | Inherited | Build step 7. |
| HUB-STD-006 | Inherited | Build step 8. It applies when a spoke needs a name hosted elsewhere. |
| HUB-STD-007 | Inherited | Build step 6 leaves it off. |
| HUB-STD-008 | Inherited | Build step 6 leaves it off. |
| HUB-STD-009 | Inherited | Build step 3. |
| HUB-STD-010 | Not applicable | The pattern creates no gateway or firewall. Their rows own the subnet sizes. |
| HUB-STD-011 | Inherited | Build step 2. |
| HUB-STD-012 | Inherited | Build step 9. |
| HUB-STD-013 | Inherited | One hub for one region. See the multi-region row in "Do not use it when". |
| HUB-STD-014 | Inherited | Build step 4. |
| HUB-STD-015 | Not applicable | The pattern creates no zonal hub service. The firewall and gateway rows own zones. |
| HUB-STD-016 | Inherited | Build step 11. Only VNets and subnets have code today. |
| HUB-STD-017 | Inherited | [Recover the hub](../../runbooks/hub-spoke-platform.md#recover-the-hub). The interval is an input. |
| HUB-STD-018 | Inherited | Build step 10. |
| HUB-STD-019 | Inherited | Build step 10 and [Check monitoring](../../runbooks/hub-spoke-platform.md#check-monitoring). |
| HUB-STD-020 | Inherited | Build step 10. The Network Watcher row owns the design. |
| HUB-STD-021 | Not applicable | The pattern creates no hub service with diagnostic settings. The firewall and gateway rows own them. |
| HUB-STD-022 | Inherited | Build step 11. |
| HUB-STD-023 | Inherited | Build step 1. |
| HUB-STD-024 | Inherited | [Add a spoke](../../runbooks/hub-spoke-platform.md#add-a-spoke). |
| HUB-STD-025 | Inherited | [Remove a spoke](../../runbooks/hub-spoke-platform.md#remove-a-spoke). |
| HUB-STD-026 | Inherited | Add a spoke, step 2. |
| HUB-STD-027 | Inherited | Add a spoke, step 2. |
| HUB-STD-028 | Inherited | Build step 7. |
| HUB-STD-029 | Inherited | Build step 6 and the state backend input. |
| HUB-STD-030 | Inherited | Change a peering, route or rule, step 1. |
| HUB-STD-031 | Inherited | Build step 12 and Change a peering, route or rule, step 5. |
| HUB-STD-032 | Inherited | [Review drift](../../runbooks/hub-spoke-platform.md#review-drift). |
| HUB-STD-033 | Inherited | Build step 11. |
| HUB-STD-034 | Inherited | [Check monitoring](../../runbooks/hub-spoke-platform.md#check-monitoring), last step. |

## Run it

The network operator owns the hub, peerings and route tables. Each spoke owner owns its VNet's flows and workload controls.
The governance owner owns tag values and cost allocation. Operations owns alerts and recovery rehearsals.

| Alert | Signal | Note |
| --- | --- | --- |
| Peering, route table or group changed | Activity log alert rule. See [Check monitoring](../../runbooks/hub-spoke-platform.md#check-monitoring) | It reports who changed it, not whether it was approved. Compare with the change record |
| Peering not `Connected` | No verified alert signal. Use the manual check in the runbook | Do not assume an alert exists |
| Approved flow fails | Connection monitor, if you create one | Cost and design belong to the Network Watcher row |

| Change | How to do it safely |
| --- | --- |
| Add or retire a spoke | [Add a spoke](../../runbooks/hub-spoke-platform.md#add-a-spoke) and [Remove a spoke](../../runbooks/hub-spoke-platform.md#remove-a-spoke). The network operator approves |
| Change a peering, route or rule | [Change a peering, route or rule](../../runbooks/hub-spoke-platform.md#change-a-peering-route-or-rule). Test allowed and denied paths after |
| Change an address range of a peered network | [Change the address space of a peered network](../../runbooks/hub-spoke-platform.md#change-the-address-space-of-a-peered-network). Microsoft says resizing causes no downtime on the space already peered, but each remote peering must be synced. See [Microsoft's page on peered address space](https://learn.microsoft.com/azure/virtual-network/update-virtual-network-peering-address-space), checked 2026-12-10 |

Recovery is in [Recover the hub](../../runbooks/hub-spoke-platform.md#recover-the-hub). It is untested.

## Gaps and limits

- No Terraform composes the platform. Peerings, route tables and rules have no code, no Checkov check, no OPA policy and no Azure Policy definition.
- GR-001 checks subnet group association and default outbound access only. Nothing checks deny rules, peering, routes or reachability.
- Nothing was deployed or tested in Azure. The Microsoft Learn pages cited here were checked on 2026-12-10, but no quoted claim is recorded in `sources/claims/` yet. Azure property names, the HUB-STD-010 subnet size and the DNS statement in HUB-STD-006 are unverified.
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
