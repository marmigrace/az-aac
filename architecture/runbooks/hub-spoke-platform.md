---
type: runbook
maturity: guidance
sources_checked: '2026-12-10'
review_by: 2027-06-08
---

# Hub-spoke platform operations and recovery

> **No step in this runbook has been tested.** The hub-spoke test kit passed one Azure test run on 2026-12-11 ([evidence](../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)), but that run did not follow this runbook.
> The Microsoft Learn pages cited here were checked on 2026-12-10. The commands
> and Azure property names were not run and stay unverified. Intervals, targets,
> thresholds and approvers are the adopting organisation's inputs.

## Scope

Operation of one regional hub VNet and its peered spoke VNets, built from the
[hub-spoke pattern](../patterns/networking/hub-spoke-platform.md) against the
[standard](../standards/hub-spoke-platform.md). It covers change, monitoring, drift
review and recovery of peerings, route tables, rules and address planning.

Terms. A **VNet** is a virtual network. A **hub** is the VNet that holds shared
network services. A **spoke** is a consumer's VNet. A **peering** is a direct link
between two VNets. An **NSG** is a network security group, a set of allow and deny
rules. The **flow matrix** is the approved list of traffic flows. **GR-001** is the
guardrail that checks each subnet has an NSG and has default outbound access off.

Each VNet and its subnets are managed by the
[VNet module](../../infra/terraform/modules/networking/virtual-network/README.md) and
operated with the [VNet runbook](virtual-network.md). Firewall, gateway, DNS,
private endpoints and NAT gateways belong to other rows and are not covered.
The reference landing zone root creates VNets and peerings in code (exercised
in the [11 December Azure test](../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md),
without sending workload traffic). A standalone
[route table module](../../infra/terraform/modules/networking/route-table/README.md)
and an optional inspection candidate in `inspection.tf` exist in code but were
not exercised by that peering test. Steps that change unmanaged route tables are done by hand or
with your own code. Until code manages every route table, the change record is
the [command record](#prerequisites) described below.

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
  operator approves it. Apply it only from a reviewed plan, or from reviewed
  commands where no code exists.
- **Removing a deny rule opens a path.** The security owner approves it.
- **Route tables, and peerings made outside the landing zone root, are lost if the command record is lost.**
  Keep the record as described under Prerequisites.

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
| Platform owner | Resource groups, subscriptions, quotas, names, remote state backend | Backend and quota changes |
| Identity owner | Role assignments, the identity that runs the peering step | Role assignments |

## Prerequisites

Check each one before an incident.

- An approved address plan and flow matrix. Expected: both exist and name an owner.
  If not, stop and ask the network owner.
- Code and protected state for the VNets, subnets and peerings (HUB-STD-016). Expected: a
  plan from stored code shows no changes. If it does, resolve that first.
- A command record for everything built by hand, including any unmanaged
  route table, route table association, NSG rule, or peering made outside
  the landing zone root. Keep it outside source
  control with restricted access. It holds the exact commands run, with the values
  used, the date and who ran them. An ARM or Bicep export of the resource, taken
  after each change, is an accepted alternative. Expected: the latest entry for
  each hand-built peering and route table matches the live resource when you list it. If it
  does not, find out who changed it and update the record or the resource. Replace
  this record with code by the date the network owner sets (HUB-STD-016).
- Write access limited to the network operator group (HUB-STD-012). Expected: a
  spoke owner's write to a route table, a peering, an NSG deny rule and a subnet's
  route table association is each refused. If not, tell the security owner.
- A test client in each spoke and in the hub, and your Azure CLI sign-in with read
  access to all of them. Expected: you can sign in and list each VNet. If not,
  ask the network operator for access.
- Alerts from [Check monitoring](#check-monitoring), in place. Expected: step 1 of
  that section passes. If not, create them before changing anything.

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
   Expected: the plan passes the VNet checks and the subnets exist. If not, fix the
   plan and do not apply it.
4. Add the deny rules for peered traffic outside the flow matrix first, then the allow
   rules for approved flows (HUB-STD-004). Give each deny rule a higher priority than
   the default allow rules, and each allow rule a higher priority than the deny rule
   it carves out of. Do not use the `VirtualNetwork` tag alone as the source or
   destination of a deny rule, because that can also block traffic inside the spoke.
   Use the peered address ranges, or put an allow rule for the spoke's own range at a
   higher priority than the deny rule. Expected: each group lists the deny rule with a
   higher priority than the default allow rules, and a test between two subnets of
   the spoke still works. If not, correct the rule order before peering.
5. Turn on virtual network flow logs for the spoke VNet, and check that the activity
   log alert rules cover the spoke's resource group (HUB-STD-018, VNET-STD-004).
   Expected: the flow log setting shows enabled and the alert rules list the spoke's
   resource group. If not, fix them before you peer, so the first traffic is logged.
6. Check the [peering restrictions](../patterns/networking/hub-spoke-platform.md#build-it)
   before creating the peering pair (HUB-STD-002, 007, 008). Stop if the spoke
   needs forwarding or gateway transit. Recording that need does not change
   the policy checks. The landing zone root applies the same options to all spokes.
   Use the network operator role (HUB-STD-012). Enable virtual network access
   on both peerings. Keep forwarding, gateway transit and remote gateway use off.
   Run `az network vnet peering list --resource-group <resource-group> --vnet-name <vnet-name> --query "[].{name:name, state:peeringState, vnetAccess:allowVirtualNetworkAccess, forwarded:allowForwardedTraffic, gatewayTransit:allowGatewayTransit, remoteGateways:useRemoteGateways}" --output table`
   on the hub and on the spoke. Expected: both rows show `Connected` and `vnetAccess` is
   `True`. `forwarded` is `False` on both sides. `gatewayTransit` is `False` on the hub's
   row and `remoteGateways` is `False` on the spoke's row. If not, check that both directions exist and fix the setting. Add the commands
   you ran to the command record.
7. If a path runs through a hub firewall or appliance, create the forward and return
   routes and attach the route table with the module's `route_table_id`
   (HUB-STD-005, 028). Skip this step if no path needs a route. Expected: effective
   routes on a test network interface in the spoke and in the hub show the designed
   next hops. If not, correct the route table and test again. Add the commands to the
   command record.
8. Check name resolution if a spoke needs names hosted elsewhere (HUB-STD-006). Skip
   this step if none does. Record at least each name, where it is hosted, the resolver
   the spoke uses and the zone owner. Expected: each required name returns the
   designed address from the spoke test client. If not, check the resolver record
   against the failing name.
9. Check that [Connection Monitor](../standards/hub-spoke-platform.md)
   supports the source host and protocol (HUB-STD-020). Check the extension and outbound path.
   For HTTP, TCP or ICMP, create a test group per approved flow and verify the failure alert reaches the responder.
   For UDP, an unsupported host or a probe that cannot run, stop onboarding and record the gap.
   Step 10 tests a change. It cannot replace continuous monitoring.
10. Test one allowed and one denied path (HUB-STD-031). Expected: the allowed path
    is reachable and the denied path is blocked. If not, go to
    [Recover the hub](#recover-the-hub).
11. Record the owner and the approvals (HUB-STD-023). Expected: the platform record
    lists the spoke. If not, add it before you close the request.

## Change a peering, route or rule

When to use this: any change to a peering, route table or network security group.

1. Compare each path the change adds or removes with the approved flow matrix
   (HUB-STD-030). Expected: every path is in the matrix, and no spoke-to-spoke path
   appears unless the matrix names it (HUB-STD-003). If not, stop.
2. Confirm one owner manages the resource, and one state holds it if code manages it
   (HUB-STD-028, 029). Expected: the owner is named and the resource is in one state
   or in the command record. If not, stop.
3. Where code exists, create a plan, save it to a file and read it. Where none exists,
   write the exact commands in the change record. Expected: no unplanned deletion or
   replacement of a peering, route table or VNet. If any, reject the plan or the
   commands.
4. Get the network operator's approval. If the change removes a deny rule or opens a
   path, also get the security owner's approval. A second person who did not write the
   change reads the plan or commands and approves. Then apply that saved plan or those
   commands only. Expected: every approval is recorded and the apply finishes with no
   error. If an approval is missing, do not apply. If the apply fails, follow
   [Rollback](#rollback).
5. Test one allowed path and one denied path from a test client (HUB-STD-031).
   Use [connection troubleshoot](https://learn.microsoft.com/azure/network-watcher/connection-troubleshoot-manage)
   and open new connections, because a rule change affects new connections only.
   Expected: the allowed path is reachable and the denied path is blocked. If not,
   follow [Rollback](#rollback).
6. Keep the plan or commands, approvals and test result as evidence, and update the
   command record. Expected: all of them are stored. If not, store them before you
   close the change.

## Change the address space of a peered network

When to use this: a peered hub or spoke needs a larger or different address range.
Sources: the
[peering overview](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview) and the
[peered address space page](https://learn.microsoft.com/azure/virtual-network/update-virtual-network-peering-address-space),
checked on 2026-12-10. The feature does not support peering with a classic virtual network.
This section is the only place that holds the resize detail. The pattern and the standard link here.

1. Get the network owner's approval and update the address plan first (HUB-STD-001, 011).
   Expected: the new range does not overlap any range in the plan, any connected network or any
   planned network. If it does, stop.
2. If you delete a range, confirm it is empty. Expected: no subnet or resource uses it. If not, stop.
3. Change the address space on the VNet, from reviewed code where code exists. Expected: the
   change finishes with no error. Microsoft says traffic on the space that is already peered
   keeps flowing during the change. If it fails, stop and keep the error text.
4. Sync the peering on each remote VNet, one peering at a time. In the portal or Azure PowerShell,
   follow the peering overview. With the Azure CLI, run
   `az network vnet peering sync --resource-group <resource-group> --vnet-name <remote-vnet-name> --name <peering-name>`
   or `az network vnet peering update --resource-group <resource-group> --vnet-name <remote-vnet-name> --name <peering-name> --sync-remote`.
   Expected: the command finishes with no error and the peering still shows `Connected`.
   If not, do not change another range until you know why.
5. List the peerings on each side with the command in [Add a spoke](#add-a-spoke), step 6.
   Expected: every row shows `Connected`. Whether the list shows the new range is not
   confirmed, so also read the remote VNet's peering in the portal. If a row is not
   `Connected`, go to [Recover the hub](#recover-the-hub).
6. Update the routes, rules and flow matrix that refer to the new range (HUB-STD-005, 004), then test
   one allowed and one denied path (HUB-STD-031). Expected: the allowed path is reachable and the
   denied path is blocked. If not, follow [Rollback](#rollback).

## Check monitoring

Run it at the interval the operations owner sets.

1. List the activity log alert rules for peering, route table and network security
   group writes and deletes (HUB-STD-018). Expected: each rule is enabled and its action
   group names an owner. If not, create the rule.
2. Change a test route table tag, or another harmless property, in a test spoke. Expected:
   the alert reaches the named owner. If not, fix the rule before relying on it.
3. List the peerings on the hub and each spoke with the command in
   [Add a spoke](#add-a-spoke), step 6 (HUB-STD-019). Expected: every row shows
   `Connected`. If not, go to [Recover the hub](#recover-the-hub).
4. Confirm virtual network flow logs arrive for the hub and each spoke (NSG flow logs
   retire on 2027-09-30), and that each approved flow's connection monitor test shows
   passing (HUB-STD-020). Expected: records are recent. If not, check the
   flow log settings and the storage account.
5. Review peering data volume and hub service charges against the allocation rule
   (HUB-STD-033, 034). Expected: each charge has an owner and any rise has an explanation.
   If not, raise it with the governance owner.

## Review drift

Run it at the interval the operations owner sets (HUB-STD-032).

1. Create a plan from the stored code for the VNets and subnets. For peerings, route
   tables and rules with no code, list each live resource and compare it with the
   latest command record or export. Expected: no changes and no differences. If there
   are some, check the activity log for who made them and whether an approved change
   explains each one. Do not apply a plan to hide a drift that may be an emergency fix.
2. List the peerings and settings, then compare them with the record. Expected: forwarded
   traffic and gateway transit are off except where recorded. If not, tell the network
   operator and record the difference in step 6.
3. Read the effective routes and security rules on a test network interface in each
   spoke. Expected: next hops match the design and the deny rules are present. If a deny
   rule is missing, tell the security owner at once and treat it as an open path.
4. List the resources in the hub (HUB-STD-009). Expected: only shared network
   services appear. If a workload resource appears, raise it with the network owner.
5. Check each peering against onboarding records and the retired spokes list
   (HUB-STD-025). Expected: no peering without a record or to a retired spoke. If one
   exists, follow [Remove a spoke](#remove-a-spoke) or ask the network owner for the
   missing record.
6. Record differences and their owners. Expected: each has an owner and a date. If not,
   ask the network operator to name an owner.

## Recover the hub

When to use this: a spoke loses its path, a peering is removed or not `Connected`, a
route table or rule was changed wrongly, or the hub configuration is lost.
Recovery was never tested. Rehearse it at the interval the operations owner sets
(HUB-STD-017).

1. Record what is affected and when it began. Expected: the notes name the spokes and
   paths. If not, ask the spoke owners which paths fail.
2. Check the symptom against the cause.
   - **Peering removed or not `Connected`:** recreate both directions from code or
     from the command record. Expected: both rows show `Connected`. If not, check the
     address ranges for overlap and the record for the settings used.
   - **Wrong route or rule:** reapply the last approved version, from code as a saved
     plan, or from the command record or export where no code exists. Expected:
     effective routes match the design. A rule change affects new connections only. If
     not, go to step 3.
   - **Names do not resolve:** check the DNS design against the failing name. Expected: it
     returns the designed address. If not, ask the owner of the zone or resolver named
     in the DNS record.
   - **Hub firewall or gateway failed:** restore it through its own row's procedure, then
     check that route next hops still match its address. Expected: the next hops match.
     If not, correct the route and test again.
   - **A path is open that should be closed:** contain it with an approved deny rule, keep
     evidence and tell the security owner. Do not open broad rules as a workaround.
     Expected: the denied-path test is blocked. If not, tell the security owner at once.
3. If the hub configuration is lost, recover state from the protected backend for
   what code manages, and the command record or exports for the rest. Inventory
   peerings, route tables and dependants before you recreate anything. Rebuild in this
   order: hub VNet, spoke VNets and NSG rules (deny rules before allow rules), then
   peerings, then route tables. The deny rules go in before the peerings so no path
   opens unprotected. Expected: a plan from stored code shows no changes, and each
   hand-built resource matches its record. If code, state or the record is lost too,
   stop and escalate.
4. Test one allowed path and one denied path from each affected spoke (HUB-STD-031).
   Expected: the allowed path is reachable and the denied path is blocked. If not, go
   back to step 2 for that path.
5. After a rehearsal, write the record (HUB-STD-017): the date, who ran it, what was
   rebuilt, which paths were tested, the result and each gap found. Expected: the
   record is stored with the evidence and is dated inside the rehearsal interval. If
   not, the rehearsal does not count.

## Remove a spoke

When to use this: a spoke retires. Deleting a peering stops traffic at once.

1. Confirm the spoke owner, the network owner and the security owner approve the
   removal (HUB-STD-025). The security owner approves because rules are removed.
   Expected: all three approvals are recorded. If not, stop.
2. List the flows, routes and rules that refer to the spoke. Expected: the list is
   complete. If not, read the peerings, route tables and NSGs again before you go on.
3. Remove the peering in both directions first, then the routes, then the rules, from
   reviewed code or reviewed commands. Delete the spoke VNet and its connection monitor
   tests, or confirm the spoke owner has deleted them. Expected: the plan or commands
   show only those changes, and the spoke VNet and its monitor tests no longer exist.
   If the plan shows more, reject it. If the spoke VNet or its tests remain, stop
   until the spoke owner confirms their deletion.
4. Return the address range to the plan. Expected: the plan shows it as free. If not,
   ask the network owner to update it.
5. Add the spoke to the retired spokes list. Check no peering, route or rule refers to
   the spoke, and update the command record. Expected: the spoke is on the list and none
   does. If one does, remove it by the same steps.

## Rollback

- Where code exists, revert the source change, then create and approve a new plan. Do
  not apply a stale plan.
- Where no code exists, use the command record. Run the commands that undo the last
  change, or recreate the resource from the last export or recorded commands. Have a
  second person read them before you run them, then update the record.
- A deleted peering or route table cannot be undone. Recreate it from code, or from the
  command record until code exists.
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
flow matrices, plans, command records and exports, approvals, path test results,
drift reviews, alert test results, rehearsal records, cost allocation and incident
notes. Protect state, plans and outputs. The owner of this evidence and its retention
period are not set here. The adopting organisation must set both.
