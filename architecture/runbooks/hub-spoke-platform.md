---
type: runbook
maturity: guidance
sources_checked: '2026-12-10'
review_by: 2027-06-08
---

# Hub-spoke platform operations and recovery

> **No step in this runbook has been tested.** Nothing has been deployed to Azure.
> The Microsoft Learn pages cited here were checked on 2026-12-10. The commands
> and Azure property names were not run and stay unverified. Intervals, targets,
> thresholds and approvers are the adopting organisation's inputs.

## Scope

Operation of one regional hub VNet and its peered spoke VNets, built from the
[hub-spoke pattern](../patterns/networking/hub-spoke-platform.md) against the
[standard](../standards/hub-spoke-platform.md). It covers change, monitoring, drift
review and recovery of peerings, route tables, rules and address planning.

Each VNet and its subnets are managed by the
[VNet module](../../infra/terraform/modules/networking/virtual-network/README.md) and
operated with the [VNet runbook](virtual-network.md). Firewall, gateway, DNS,
private endpoints and NAT gateways belong to other rows and are not covered.
No code creates peerings or route tables yet, so steps that change them are done by
hand or with code you write.

## Data loss and one-way choices

None of these steps deletes stored data. These steps cut traffic or are hard to undo:

- **Deleting a peering stops traffic between the two networks at once.** The
  network operator approves it. Recreate both directions to restore it.
- **Changing the address range of a peered network needs a sync on each remote
  peering.** The network owner approves it. Microsoft says resizing causes no
  downtime on the space already peered. A range you delete must be empty. A new
  range must not overlap. Use
  [Change the address space of a peered network](#change-the-address-space-of-a-peered-network).
  See the
  [peered address space page](https://learn.microsoft.com/azure/virtual-network/update-virtual-network-peering-address-space)
  (checked 2026-12-10).
- **A route table change can drop traffic or bypass inspection.** The network
  operator approves it. Apply it only from a reviewed plan.
- **Removing a deny rule opens a path.** The security owner approves it.

## Roles

Generic roles. No person or team is assigned.

| Role | Does | Approves |
| --- | --- | --- |
| Network operator | Peerings, route tables, plans, drift review, incidents | Changes to the hub, peerings and routes |
| Network owner | Address plan, topology, limits | Address ranges and new spokes |
| Spoke owner | Spoke flows, test clients, workload tests | Own flow list |
| Security owner | Flow matrix, deny rules, exceptions | Flows and rule removal |
| Governance owner | Tag values, cost allocation | Allocation rule |
| Operations owner | Alerts, action group, rehearsals | Intervals |

## Prerequisites

Check each one before an incident.

- An approved address plan and flow matrix. Expected: both exist and name an owner.
- Code and protected state for the hub, peerings and route tables
  (HUB-STD-016). Expected: a plan from stored code shows no changes. If it
  does, resolve that first.
- Write access limited to the network operator group (HUB-STD-012). Expected: a
  spoke owner's write to a route table is refused.
- A test client in each spoke and in the hub, and your Azure CLI sign-in with read
  access to all of them.
- Alerts from [Check monitoring](#check-monitoring), in place.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Spoke cannot reach the hub or another spoke | Peering state in the VNet's peering list. Effective routes on the network interface | [Recover the hub](#recover-the-hub) |
| Peering, route table or group changed | Activity log alert rule (HUB-STD-018). Not tested | [Review drift](#review-drift) |
| A path is open that should be closed | No verified signal. A denied-path test from [Change a peering, route or rule](#change-a-peering-route-or-rule) | [Recover the hub](#recover-the-hub) |
| A name does not resolve from a spoke | Name lookup from a test client | [Recover the hub](#recover-the-hub) |
| Cost rises | Cost report, peering data volume | [Check monitoring](#check-monitoring), last step |

## Add a spoke

When to use this: a consumer asks to connect a new network.

1. Collect the onboarding record: flow list with both directions, address allocation,
   spoke owner, support contact and test client (HUB-STD-024). Expected: the
   network owner and the security owner approve it. If not, stop.
2. Compare the range with the address plan, connected networks and planned
   networks (HUB-STD-001). Check the peering count and the routes in each affected
   table against the
   [current limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits)
   (HUB-STD-026, 027). The route limit differs between Microsoft pages, so the network
   owner records the limit that applies. Expected: no overlap and room under every
   limit. If not, return the request to the network owner.
3. Create the spoke VNet with the VNet module, in the hub's region (HUB-STD-014).
   Expected: the plan passes the VNet checks and the subnets exist.
4. Add the deny rules for peered traffic outside the flow matrix, then the allow
   rules for approved flows (HUB-STD-004). Expected: each group lists the deny
   rule with a higher priority than the default allow rules.
5. Create the peering in both directions, with `--allow-vnet-access` set (the Azure
   CLI defaults it to false) and with forwarded traffic and gateway transit off
   unless a recorded path needs them (HUB-STD-002, 004, 007, 008). Microsoft's
   example also passes `--allow-forwarded-traffic`. Leave it out unless a recorded
   path needs it. A spoke that uses a hub gateway needs forwarded traffic allowed.
   Run `az network vnet peering list --resource-group <resource-group> --vnet-name <vnet-name> --query "[].{name:name, state:peeringState, vnetAccess:allowVirtualNetworkAccess}" --output table`
   on each side. Expected: both rows show `Connected` and `vnetAccess` is `True`.
   If not, check that both directions exist.
6. Create the forward and return routes and attach the route table with the module's
   `route_table_id` (HUB-STD-005, 028). Expected: effective routes on a test
   network interface in the spoke and in the hub show the designed next hops.
7. Check name resolution if a spoke needs names hosted elsewhere (HUB-STD-006).
   Expected: each required name returns the designed address from the spoke test client.
8. Test one allowed and one denied path (HUB-STD-031). Expected: the allowed path
   is reachable and the denied path is blocked. If not, go to
   [Recover the hub](#recover-the-hub).
9. Record the owner and the approvals (HUB-STD-023). Expected: the platform record lists the spoke.

## Change a peering, route or rule

When to use this: any change to a peering, route table or network security group.

1. Compare each path the change adds or removes with the approved flow matrix
   (HUB-STD-030). Expected: every path is in the matrix, and no spoke-to-spoke path
   appears unless the matrix names it (HUB-STD-003). If not, stop.
2. Confirm one owner and one state manage the resource (HUB-STD-028, 029).
   Expected: the owner is named and the resource is in one state. If not, stop.
3. Create a plan, save it to a file and read it. Expected: no unplanned deletion or
   replacement of a peering, route table or VNet. If any, reject the plan.
4. Get the network operator's approval, then apply that saved plan only.
   Expected: the apply finishes with no error.
5. Test one allowed path and one denied path from a test client (HUB-STD-031).
   Use [connection troubleshoot](https://learn.microsoft.com/azure/network-watcher/connection-troubleshoot-manage)
   and open new connections, because a rule change affects new connections only.
   Expected: the allowed path is reachable and the denied path is blocked. If not,
   follow [Rollback](#rollback).
6. Keep the plan, approval and test result as evidence. Expected: all three are stored.

## Change the address space of a peered network

When to use this: a peered hub or spoke needs a larger or different address range.
Sources: the
[peering overview](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview) and the
[peered address space page](https://learn.microsoft.com/azure/virtual-network/update-virtual-network-peering-address-space),
checked on 2026-12-10. The feature does not support peering with a classic virtual network.

1. Get the network owner's approval and update the address plan first (HUB-STD-001, 011).
   Expected: the new range does not overlap any range in the plan, any connected network or any
   planned network. If it does, stop.
2. If you delete a range, confirm it is empty. Expected: no subnet or resource uses it. If not, stop.
3. Change the address space on the VNet, from reviewed code where code exists. Expected: the
   change finishes with no error. Microsoft says traffic on the space that is already peered
   keeps flowing during the change.
4. Sync the peering on each remote VNet, one peering at a time. In the portal or Azure PowerShell,
   follow the peering overview. With the Azure CLI, run
   `az network vnet peering sync --resource-group <resource-group> --vnet-name <remote-vnet-name> --name <peering-name>`
   or `az network vnet peering update --resource-group <resource-group> --vnet-name <remote-vnet-name> --name <peering-name> --sync-remote`.
   Expected: the command finishes with no error and the peering still shows `Connected`.
   If not, do not change another range until you know why.
5. List the peerings on each side with the command in [Add a spoke](#add-a-spoke), step 5.
   Expected: every row shows `Connected`. Whether the list shows the new range is not
   confirmed, so also read the remote VNet's peering in the portal.
6. Update the routes, rules and flow matrix that refer to the new range (HUB-STD-005, 004), then test
   one allowed and one denied path (HUB-STD-031). Expected: the allowed path is reachable and the
   denied path is blocked.

## Check monitoring

Run it at the interval the operations owner sets.

1. List the activity log alert rules for peering, route table and network security
   group writes and deletes (HUB-STD-018). Expected: each rule is enabled and its action
   group names an owner. If not, create the rule.
2. Change a test route table tag, or another harmless property, in a test spoke. Expected:
   the alert reaches the named owner. If not, fix the rule before relying on it.
3. List the peerings on the hub and each spoke with the command in
   [Add a spoke](#add-a-spoke), step 5 (HUB-STD-019). Expected: every row shows
   `Connected`. If not, go to [Recover the hub](#recover-the-hub).
4. Confirm virtual network flow logs arrive for the hub and each spoke (NSG flow logs
   retire on 2027-09-30), and that any connection monitor shows
   each approved flow as passing (HUB-STD-020). Expected: records are recent. If not, check the
   flow log settings and the storage account.
5. Review peering data volume and hub service charges against the allocation rule
   (HUB-STD-033, 034). Expected: each charge has an owner and any rise has an explanation.
   If not, raise it with the governance owner.

## Review drift

Run it at the interval the operations owner sets (HUB-STD-032).

1. Create a plan from the stored code for the hub, peerings and route tables.
   Expected: no changes. If there are changes, check the activity log for who made them
   and whether an approved change explains each one. Do not apply a plan to hide a drift
   that may be an emergency fix.
2. List the peerings and settings, then compare them with the record. Expected: forwarded
   traffic and gateway transit are off except where recorded.
3. Read the effective routes and security rules on a test network interface in each
   spoke. Expected: next hops match the design and the deny rules are present.
4. List the resources in the hub (HUB-STD-009). Expected: only shared network
   services appear. If a workload resource appears, raise it with the network owner.
5. Check each peering against onboarding records and the retired spokes list
   (HUB-STD-025). Expected: no peering without a record or to a retired spoke.
6. Record differences and their owners. Expected: each has an owner and a date.

## Recover the hub

When to use this: a spoke loses its path, a peering is removed or not `Connected`, a
route table or rule was changed wrongly, or the hub configuration is lost.
Recovery was never tested. Rehearse it at the interval the operations owner sets
(HUB-STD-017).

1. Record what is affected and when it began. Expected: the notes name the spokes and paths.
2. Check the symptom against the cause.
   - **Peering removed or not `Connected`:** recreate both directions. Expected: both
     rows show `Connected`.
   - **Wrong route or rule:** reapply the last approved version from code as a saved plan.
     Expected: effective routes match the design. A rule change affects new connections only.
   - **Names do not resolve:** check the DNS design against the failing name. Expected: it
     returns the designed address.
   - **A path is open that should be closed:** contain it with an approved deny rule, keep
     evidence and tell the security owner. Do not open broad rules as a workaround.
3. If the hub configuration is lost, recover state from the protected backend. Inventory
   peerings, route tables and dependants before you recreate anything. Rebuild in this order:
   hub VNet, spoke peerings, route tables, deny and allow rules. Expected: a plan from stored
   code shows no changes. If code or state is lost too, stop and escalate.
4. Test one allowed path and one denied path from each affected spoke (HUB-STD-031).
   Expected: the allowed path is reachable and the denied path is blocked.
5. Hub firewall or gateway failure: restore it through its own row's procedure, then
   check that route next hops still match its address. Expected: the next hops match.

## Remove a spoke

When to use this: a spoke retires. Deleting a peering stops traffic at once.

1. Confirm the spoke owner and network owner approve the removal (HUB-STD-025).
   Expected: both approvals are recorded. If not, stop.
2. List the flows, routes and rules that refer to the spoke. Expected: the list is complete.
3. Remove the rules and routes, then the peering in both directions, from reviewed code.
   Expected: the plan shows only those changes. If it shows more, reject it.
4. Return the address range to the plan. Expected: the plan shows it as free.
5. Check no peering, route or rule refers to the spoke. Expected: none does.

## Rollback

- Revert the source change, then create and approve a new plan. Do not apply a stale plan.
- A deleted peering or route table cannot be undone. Recreate it from code.
- A rollback must not weaken a deny rule. Use the exception process instead.

## Not covered

The owners named in the roles table must write each of these.

- Firewall, gateway, DNS, NAT gateway and private endpoint operation. Other rows own them.
- Recovery of a lost region. A separate multi-region design is needed.
- An alert for peering state. No verified signal exists, so the check is manual.
- Automated path tests. Only manual tests exist.
- Changing the address range of a peering with a classic virtual network. The feature does not support it.
- How to read the synced address ranges from the command line. The page was not checked for it.

## Evidence to keep

Keep outside source control, with restricted access: onboarding records, approved
flow matrices, plans, approvals, path test results, drift reviews, alert test results,
rehearsal records, cost allocation and incident notes. Protect state, plans and outputs.
