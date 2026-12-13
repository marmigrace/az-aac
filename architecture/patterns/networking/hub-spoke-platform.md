---
type: pattern
maturity: buildable
sources_checked: null
review_by: 2027-06-08
---

# Hub-spoke platform: one regional hub and peered spokes

**Buildable**, version 0.2, 2026-12-13. The network owner runs this pattern.

Use the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
to build one hub virtual network (VNet), one or more spoke VNets and both directions of each peering.
A peering links two VNets. Reserve the hub for shared network services and place workloads in spokes.
You supply the services, access rules and operating controls separately.

**Removing a spoke key can delete its VNet and both peerings.** A key change can also
replace resources. Check every deletion and replacement before applying a plan.
Plan for traffic interruption when removing a peering. A wrong route can bypass inspection or strand a workload.
The root creates no data store. Protect the state, rebuild records and externally stored logs.

The [11 December 2026 Azure kit](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)
built one hub, two spokes, three subnets and four peerings in East US. Its as-built table
records three passing checks and 31 unchecked requirements. It sent no traffic and did
not rehearse recovery. The [Azure Foundation matrix](../../releases/azure-foundation/test-matrix.md)
uses a different, synthetic configuration. The kit cannot verify that release or a workload.

Use the [catalogue entry](../../pattern-catalogue.md#networking-hubspoke-standard) for maturity.
The older guidance label in the root README predates this assessment. The kit tested the
root, not the full operating procedure in the runbook.

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) remains
Recommended. The adopting organisation decides whether to accept this design.

## Use this pattern?

The [Terraform root](../../../infra/terraform/environments/reference-landing-zone/main.tf)
calls the [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
for every network in one subscription and one region. It can associate existing network
security groups (NSGs) and route tables with subnets. The default inputs create no rules, routes or alerts.

The [optional network paths](../../../infra/terraform/environments/reference-landing-zone/README.md#optional-network-paths) cover a two-spoke inspection example and registry endpoints with private DNS. Forwarding remains blocked. Keep both paths disabled for the base topology. The root accepts subnet inputs but does not expose every module option.

Use it when several separately managed networks need the same shared services and one team can run them. See the
[reference architecture](../../reference-architectures/networking/hub-spoke-platform.md) and the
[networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Networks share nothing | You pay for a hub and its owner for no gain | Isolated VNets from the [VNet pattern](virtual-network.md) |
| You want Microsoft to run the hub | This pattern is a customer-managed hub | [Virtual WAN](../../reference-architectures/networking/virtual-wan-platform.md) |
| Multiple subscriptions or regions | This root uses one subscription and region | Plan separate deployments and recovery for each scope |
| A path needs forwarding or gateway transit | The peering policies reject those settings | Review the [firewall](firewall-standard.md) or [hybrid](hybrid-standard.md) design and resolve the policy gap first |

Budget for [peering traffic](https://learn.microsoft.com/azure/virtual-network/virtual-network-cost-optimization),
hub services, public addresses, log ingestion and retention, test clients and monitoring.
Include distributed denial of service (DDoS) protection if selected.
The kit's AUD 0.00 estimate excluded real traffic and was never a bill.

### What you supply

Use the [root inputs](../../../infra/terraform/environments/reference-landing-zone/variables.tf) and
[example values](../../../infra/terraform/environments/reference-landing-zone/README.md#inputs).
Keep credentials, real identifiers and ranges, state, plans and variable files out of version control.

| Input | Required decision or value | Owner |
| --- | --- | --- |
| Azure scope | One runtime `subscription_id`, one approved `location`, existing resource groups and VNet names | Platform owner |
| Address plan | A `hub` object and a non-empty `spokes` map with stable keys. Use canonical IPv4 network prefixes in `address_space`. | Network owner |
| Subnets | An explicit `subnets` map for clients and services. Supply names, canonical IPv4 `address_prefixes`, an existing `network_security_group_id` per subnet and any existing `route_table_id` | Network owner |
| Flow matrix | List source, destination, direction, protocol, port and owner for every approved flow. Record routing, inspection, egress and DNS needs. | Security and spoke owners |
| Peering | Keep `peering_allow_forwarded_traffic`, `peering_allow_gateway_transit` and `peering_use_remote_gateways` false for every spoke. | Network owner |
| Access and state | Operator identity, permitted scopes and a protected backend with tested recovery | Identity and platform owners |
| Tags and costs | One `tags` map with `cost_centre`, `owner`, `environment` and `data_classification`. Record budget, allocation rule and cost review interval. | Governance owner |
| Monitoring and recovery | Central workspace, same-region flow log storage, alert recipients, log retention, evidence owner, retention period, peering and drift review intervals, restoration target and rehearsal interval | Operations owner |
| Testing | Named owners and authorised clients for the hub and each affected spoke, access and expected results for both allowed and denied traffic | Network and spoke owners |
| Protection | Workload transport controls and a dated DDoS Protection decision for the hub VNet | Security owner |

### Decide before you create it

| Decision | Consequence and action |
| --- | --- |
| Address space | Reject overlapping ranges in the [peering plan](https://learn.microsoft.com/azure/virtual-network/virtual-network-manage-peering). Include connected and planned networks. [Sync peers after resizing](https://learn.microsoft.com/azure/virtual-network/update-virtual-network-peering-address-space). |
| Internet access | The module disables default outbound access. Choose an [explicit outbound method](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access) for internet access. When changing subnet privacy, plan to stop, deallocate and restart existing virtual machines. Test outbound access again. Follow [VNET-STD-006](virtual-network.md#default-outbound-access) when choosing the path. The root supplies no NAT gateway. |
| Spoke connectivity | [Hub peerings do not provide transit](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke). Default to no spoke-to-spoke path. Treat direct spoke paths as a potential inspection bypass. Check every proposed path. |
| Security rules | Apply [inbound and outbound restrictions](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview) to every affected NSG. Keep management and test access available. Test rule changes with [new connections](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview). |
| Shared services | If a gateway or firewall is required, resolve its subnet sizing and zone design separately. Consult the [hub design](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke) and [Firewall FAQ](https://learn.microsoft.com/azure/firewall/firewall-faq). |

## Logical diagram

The [logical view](../../diagrams/hub-spoke-platform-logical.mmd) shows two spokes.

```mermaid
flowchart TB
  subgraph region["Regional networks in the Terraform example"]
    direction LR
    a["Spoke A virtual network"]
    h["Hub virtual network"]
    b["Spoke B virtual network"]
    a -->|"Peer with hub"| h
    h -->|"Peer with A"| a
    b -->|"Peer with hub"| h
    h -->|"Peer with B"| b
  end
  subgraph services["Examples of separate design choices"]
    dns["DNS forwarder in hub"]
    fw["Hub firewall"]
    app["Approved destination"]
    fw -->|"Forward permitted traffic"| app
  end
  a -.->|"Optional DNS query"| dns
  b -.->|"Optional inspected route"| fw
```

Each solid peering arrow represents one configuration in the landing zone root.
The four peerings do not provide transit between spokes. Dashed arrows show optional paths.
For an inspected path, plan the firewall rules and the return route together.

The test kit supplies an existing NSG. Route tables, inspection, DNS and flow
logging need separate configuration. The Azure run checked peering settings
without sending traffic.

## Assumptions, dependencies and constraints

The root targets Terraform 1.11 or later and below 2.0. Check the selected providers,
module version and [dependency evidence](../../../docs/architecture/dependency-inventory.md).
Hold deployment while required dependencies remain unverified.

The root has no backend block. Treat state as local until you verify the backend. Before real use, configure
a protected remote backend in the adopting project. Verify the backend, access,
locking, recovery and resource inventory. One state can own all the peerings.
Never manage the same resource from two states.

## Build it

**Use one plan for this root.** It creates networks and peerings together.
For the first and every later spoke, use the runbook's onboarding steps 1 and 2.
Its steps 3 to 6 assume separate deployments and require logging before peering.
**Stop before applying** if that order is required. Choose a staged design.
Only proceed here if the network and security owners approve and record the interval
before flow logging starts. Keep workloads out until all required checks pass.
Apply the same restrictions during recovery and later changes.

Before changing any peering, route or rule, follow [change control](../../runbooks/hub-spoke-platform.md#change-a-peering-route-or-rule).
Include external plans or exact commands for controls outside this root.
Match each added or removed path to the approved flow matrix. Get recorded approval
from the network operator and an independent reviewer. Opening a path or removing a
deny also requires the security owner's approval. Stop on any mismatch or missing approval.

1. Name the network owner, spoke owners, support contacts and approvers. Record the accepted design, recovery target and change authority. Stop if a decision is missing.
2. Confirm one hub for the single region. Compare every range with the full address plan and reserve space for growth. Check that each subnet fits its VNet and overlaps no sibling. Reject a spoke key named `hub`. The [overlap check](../../../infra/terraform/environments/reference-landing-zone/variables.tf) skips ranges with equal owner keys.
3. Prepare existing groups and subnet inputs for the hub. Keep the hub for shared network services only. Confirm the groups, NSGs and any route tables exist.
4. Complete [spoke onboarding](../../runbooks/hub-spoke-platform.md#add-a-spoke) steps 1 and 2 for each spoke. Check the approved flows, addresses, owners, region and current [peering and route limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits). Record current and planned counts per VNet and route table, the applicable limits and their sources. Stop if capacity is uncertain.
5. Apply [least privilege](https://learn.microsoft.com/azure/role-based-access-control/best-practices). Restrict writes on the hub resource group, peerings, route tables, subnet associations and peered-subnet NSGs to the network operator group. Check effective and inherited permissions, including the deploying identity. Confirm spoke owners cannot change these resources. Apply the [HUB-STD-012 conditions](#controls-outside-the-root).
6. Configure the supplied NSGs on eligible subnets before peering. Apply the reserved-service-subnet exclusions in [VNET-STD-002](virtual-network.md). The [VirtualNetwork service tag](https://learn.microsoft.com/azure/virtual-network/service-tags-overview) includes peers. Compare effective rules with the flow matrix in both directions. Place specific approved allows ahead of peer-range denies, and those denies ahead of default allows. Preserve authorised local traffic. Check existing paths before proceeding and test new allowed and denied connections after the change.
7. Set [activity log alerts](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-create-activity-log-alert-rule) for writes and deletes for peerings, route tables and NSGs. Name an action group owner and test delivery. Check the [flow log storage prerequisites](https://learn.microsoft.com/azure/network-watcher/vnet-flow-logs-overview) for tier, region, subscription and tenant. Prepare central diagnostics and verify [probe support](https://learn.microsoft.com/azure/network-watcher/connection-monitor-overview) for each source, agent extension, protocol and destination. Stop if a required test cannot run.
8. Create and [check the saved plan](#check-the-plan-and-the-deployed-pairs). Link the flow matrix, plan and reviewer in the change record. Apply only that approved file. For changes or rollback, review a fresh plan. Read back both sides and recheck access. Enable flow logs for every VNet and diagnostics for the hub and its supported services. Confirm [delivery and retention](#run-it).
9. Confirm test clients are running and accessible. For each route table and every approved path through the hub, record the owner, one managing state where applicable, and the [routes](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview) in both directions. Compare [effective routes](https://learn.microsoft.com/azure/virtual-network/manage-route-table) on both running test clients with the expected next hops. Check every direct spoke peering and route against the matrix. Stop on any unapproved or bypass path.
10. For names hosted elsewhere, record the names, hosting zones, resolvers and zone owners. Resolve each required name from a client in every affected spoke. Compare the returned address with the design.
11. Create a [Connection Monitor](https://learn.microsoft.com/azure/network-watcher/connection-monitor-overview) test group and failure alert per approved flow. Verify each result and alert. Schedule dated peering checks on both sides. Check the source host and extension first. Only HTTP, TCP and ICMP probes are supported. For UDP or any other unsupported flow, record the gap and stop onboarding. A passing TCP probe cannot prove UDP delivery.
12. Keep rebuildable code and protected state for the networks, peerings and route tables. Require a clean follow-up plan. Apply the [HUB-STD-016 conditions](#controls-outside-the-root). Record the DDoS decision, rationale and cost allocation rule.
13. After each peering, route or rule change, test allowed and denied paths using new sessions. Record the date, endpoints, expected control and actual result. A timeout alone cannot establish denial. Test every required path before onboarding.
14. Rehearse [hub restoration](../../runbooks/hub-spoke-platform.md#recover-the-hub) in a test environment at the agreed interval. Record the date, restored networks, peerings, routes, results for every approved path and time against target. Resolve failures before onboarding.

### Check the plan and the deployed pairs

Initialise Terraform with the approved backend. The [offline validation example](../../../infra/terraform/environments/reference-landing-zone/README.md#validation)
disables the backend. For deployment, run `terraform plan -out plan.tfplan` with the approved inputs.
Inspect the plan for the expected networks, subnets and reciprocal peerings.
Reject missing resources, unexpected deletions or replacements, and unknown control values.
Protect the plan and its `terraform show -json plan.tfplan` output.
Run [Checkov](../../../infra/policy-as-code/VNet.md#local-checks) and
[Open Policy Agent (OPA)](../../../infra/policy-as-code/VNet.md#hub-spoke-platform-plan)
on that exact JSON. Replace fixture paths with the protected file.
Require successful checks on the intended resources before applying the saved plan.

After applying, run `az network vnet peering list --resource-group <group> --vnet-name <network> --output json`
on the hub and each spoke. Compare the [root outputs](../../../infra/terraform/environments/reference-landing-zone/outputs.tf)
with the results. Match local and remote network
IDs to each expected pair. Require one peering each way per spoke. Link both IDs to the approved onboarding record. Stop on
missing, empty, duplicate, mismatched or unexpected entries. Stop unless `peeringState` is `Connected` and
`allowVirtualNetworkAccess` is `true` on both sides. Require `allowForwardedTraffic`, `allowGatewayTransit` and `useRemoteGateways`
to be false. Record the checks and timestamps.

The OPA rules for
[forwarding](../../../infra/policy-as-code/opa/vnet/HUB_STD_007.rego) and
[gateway transit](../../../infra/policy-as-code/opa/vnet/HUB_STD_008.rego)
reject enabled settings. Stop if the design needs one. Resolve the design and policy
gap before using the optional inspected path. An approved flow alone cannot override a rule.

## Requirement inheritance

Apply the [Hub-spoke platform standard](../../standards/hub-spoke-platform.md)
and the [Virtual Network standard](../../standards/virtual-network.md) to the design.
Inherited means the named step or operating task carries the requirement.
Check the records for each deployment. No exception has been granted here.

| ID | Disposition | Reason |
| --- | --- | --- |
| HUB-STD-001 | Inherited | Address plan: Build step 2. Overlap with connected networks is VNET-STD-001. |
| HUB-STD-002 | Inherited | Two-way peering: Build step 8. |
| HUB-STD-003 | Inherited | Check every direct spoke peering and route against the approved flows before and after the change in steps 4, 6, 8 and 9. |
| HUB-STD-004 | Inherited | Deny rules: Build step 6. |
| HUB-STD-005 | Inherited | Step 9 checks the forward and return routes at both ends of each approved hub path. |
| HUB-STD-006 | Inherited | Name resolution: Build step 10. It applies when a spoke needs a name hosted elsewhere. |
| HUB-STD-007 | Inherited | Forwarded traffic: Build step 8 leaves it off. |
| HUB-STD-008 | Inherited | Gateway transit: Build step 8 leaves it off. |
| HUB-STD-009 | Inherited | Hub contents: Build step 3. |
| HUB-STD-010 | Not applicable | This configuration excludes gateway and firewall subnets. Size those in the separate service designs. |
| HUB-STD-011 | Inherited | Spare address space: Build step 2. |
| HUB-STD-012 | Inherited | Step 5 requires operator-only writes. The root cannot enforce this. See [Gaps and limits](#gaps-and-limits) for the risk decision. |
| HUB-STD-013 | Inherited | Step 2 requires exactly one hub in the single region that holds the spokes. |
| HUB-STD-014 | Inherited | Same-region hub: Build step 4. |
| HUB-STD-015 | Not applicable | Availability zones: The pattern creates no zonal hub service. The firewall and gateway rows own zones. |
| HUB-STD-016 | Inherited | Steps 8 and 12 require code, protected state and a clean plan. The root cannot rebuild external route tables. See [Gaps and limits](#gaps-and-limits). |
| HUB-STD-017 | Inherited | Recovery rehearsal: Build step 14 and [Recover the hub](../../runbooks/hub-spoke-platform.md#recover-the-hub), last step. The interval is an input. |
| HUB-STD-018 | Inherited | Steps 7 and 8 require alerts for writes and deletes and evidence of delivery. |
| HUB-STD-019 | Inherited | Step 11 and [Check monitoring](../../runbooks/hub-spoke-platform.md#check-monitoring) require dated two-sided checks at the agreed interval. |
| HUB-STD-020 | Inherited | Step 11 requires a test group and failure alert for each approved flow. |
| HUB-STD-021 | Inherited | Steps 7 and 8 and [Run it](#run-it) cover the hub VNet, each supported hub service, the central workspace and retention. |
| HUB-STD-022 | Inherited | DDoS decision: Build step 12. |
| HUB-STD-023 | Inherited | Named owners: Build step 1. |
| HUB-STD-024 | Inherited | Onboarding record: Build step 4, which requires [Add a spoke](../../runbooks/hub-spoke-platform.md#add-a-spoke), step 1, for each spoke. |
| HUB-STD-025 | Inherited | Spoke removal: [Remove a spoke](../../runbooks/hub-spoke-platform.md#remove-a-spoke). |
| HUB-STD-026 | Inherited | Step 4 records used and planned peering counts and the current limit for the hub and each spoke. |
| HUB-STD-027 | Inherited | Step 4 records existing and planned routes, the applicable limit and its source for each affected table. |
| HUB-STD-028 | Inherited | Steps 9 and 12 require one owner and one managing configuration per route table. |
| HUB-STD-029 | Inherited | Check the state inventory before step 8 and after deployment. Each peering belongs to one state. |
| HUB-STD-030 | Inherited | Change review: Change a peering, route or rule, step 1. |
| HUB-STD-031 | Inherited | Path tests: Build step 13 and Change a peering, route or rule, step 5. |
| HUB-STD-032 | Inherited | Drift review: [Review drift](../../runbooks/hub-spoke-platform.md#review-drift). |
| HUB-STD-033 | Inherited | Cost allocation: Build step 12. |
| HUB-STD-034 | Inherited | [Run it](#run-it) requires dated volume and cost reviews at the agreed interval. |

## Run it

The network operator manages the hub, peerings, route tables and rules on peered subnets.
Spoke owners maintain the flow list and workload controls. They request network changes.
Operations owns monitoring and recovery. Keep dated results with the agreed evidence owner.

| Check | Action |
| --- | --- |
| Network change | Compare each alert with the change record. Investigate unapproved changes immediately. An alert alone cannot prove approval. |
| Peering state | At the agreed interval, record both sides as described in step 8. No automatic disconnection alert has been verified. |
| Traffic | Investigate failed probes against the matrix, effective routes, DNS and NSGs. Test the probes with default outbound access off. |
| Logs | Send [VNet flow logs](https://learn.microsoft.com/azure/network-watcher/vnet-flow-logs-overview) to storage in the VNet region. Send supported hub VNet and hub service logs through [diagnostic settings](https://learn.microsoft.com/azure/azure-monitor/data-collection/diagnostic-settings) to the central Log Analytics workspace. Verify categories, receipt and retention separately. |
| Costs | At the agreed interval the governance owner records [peering volumes](https://learn.microsoft.com/azure/virtual-network/virtual-network-cost-optimization), service charges and actions. Allocate each charge to the consuming spokes or explain any difference. |

Use [Build it](#build-it) for each new spoke. Follow the [runbook](../../runbooks/hub-spoke-platform.md) for removal,
[address changes](../../runbooks/hub-spoke-platform.md#change-the-address-space-of-a-peered-network)
and drift reviews. After a failed change, stop onboarding, restore the last approved
configuration through change control and repeat the two-sided checks and path tests.
For [hub recovery](../../runbooks/hub-spoke-platform.md#recover-the-hub), restore external
controls and route tables first. Confirm their IDs. Use the single reviewed root plan
in [Build it](#build-it) and repeat all path tests. During drift reviews, treat any
enabled forwarding, gateway transit or remote gateway flag as a deviation, even if documented.

For [spoke removal](../../runbooks/hub-spoke-platform.md#remove-a-spoke), review the
combined deletion of the VNet and both peerings. Stop before removing the last spoke.
The input requires at least one. Agree a separate retirement or migration plan for the hub
and its dependencies.

## Gaps and limits

### Controls outside the root

- **HUB-STD-012.** The root sets no roles. No repository deny policy prevents someone removing a deny rule or detaching a route table. Require operator-only writes and the security owner's written risk decision with an end date. Limit emergency access to a named person, reason and expiry. Stop if the controls or decision are missing.
- **HUB-STD-016.** The root can attach external route tables but cannot rebuild those external tables. Require separate code and protected state. Stop if these are missing unless the network owner explicitly accepts a dated record of the exact commands or an ARM or Bicep export until a stated replacement date. Compare the interim record with the live resources and resolve every difference. Record any exception separately.
- Confirm service targets, the recovery design, monitoring coverage and evidence retention before adopting this pattern. Use the [routing guide](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview) to distinguish the default route limit from the higher limit with Azure Virtual Network Manager routing configuration. Check which applies.

### What the checks cover

The [Terraform tests](../../../infra/terraform/environments/reference-landing-zone/tests/hub_spoke.tftest.hcl)
use mock providers. The peering policies inspect planned settings. They cannot prove a
reverse peering exists, read its live state or prove reachability. There is no equivalent
peering check in Checkov or Azure Policy here.

| [Guardrail](../../standards/all-resources/coverage.yaml) | Coverage for this design |
| --- | --- |
| GR-001 | Partial. Checkov and OPA inspect subnet NSG association and default outbound access. An unknown inline subnet can pass Checkov while OPA fails. Check the actual rules, routes and paths separately. |
| GR-002 | No workload transport check here. Each workload owner must supply and test encryption in transit. |
| GR-003 | Partial. Checkov and OPA check four non-blank VNet tags. Check approved values separately. The Azure definition can miss whitespace-only values. Confirm policy assignments in the target scope. |

### What the Azure run established

The [kit report](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)
records hub-side checks for HUB-STD-002, HUB-STD-007 and HUB-STD-008.
The harness also read the spoke side in step 5. Step 6 skipped the lock test.
Step 7 detected and repaired one forwarding change. The report names commit
`3e43832`, which lacks the kit. The report alone cannot identify a reproducible
tested configuration. The run did not establish traffic filtering, DNS, protected state,
alert delivery, recovery or production readiness.

## Sources

- [Reference architecture](../../reference-architectures/networking/hub-spoke-platform.md),
  [standard](../../standards/hub-spoke-platform.md), [runbook](../../runbooks/hub-spoke-platform.md) and
  [VNet pattern](virtual-network.md).
- The [pattern facts file](../../../sources/claims/pattern-hub-spoke-platform.yaml) records quotations and outstanding checks. The repository chooses the configuration. Confirm applicability and obtain local approval before deployment.
- Microsoft Learn references include [hub-spoke topology](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke),
  [peering](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview),
  [manage peering](https://learn.microsoft.com/azure/virtual-network/virtual-network-manage-peering),
  [routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview),
  [network security groups](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview),
  [peered address space](https://learn.microsoft.com/azure/virtual-network/update-virtual-network-peering-address-space),
  [Azure subscription and service limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits),
  [Azure Firewall FAQ](https://learn.microsoft.com/azure/firewall/firewall-faq) and
  [Well-Architected guide for virtual networks](https://learn.microsoft.com/azure/well-architected/service-guides/virtual-network).
