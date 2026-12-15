---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Virtual Network runbook

The [11 December Azure kit](../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)
tested one network, subnet and network security group.
These operating procedures still need a rehearsal.

## Scope

Operation of one virtual network built from the
[VNet pattern](../patterns/networking/virtual-network.md). The component manages
the VNet and the subnets you list. NSGs and their rules, route tables, peering,
gateways, outbound resources, private endpoints and DNS are managed separately.
Requirements are in the [Virtual Network standard](../standards/virtual-network.md).

## Roles

Generic roles; no person or team is assigned.

| Role | Responsibility |
| --- | --- |
| Network operator | VNet configuration, plans, drift and incidents |
| Network owner | Address allocation, connectivity and outbound design |
| Workload owner | Required flows and application testing |
| Security owner | Flow and transport review, exceptions |
| Service owner | With the network owner, private endpoints, DNS and public access for its service |
| Governance owner | Tag values, policy scope and cost allocation |
| Approver | Authorises changes; must be agreed before use |

## Prerequisites

- An existing resource group and approved region.
- An address range that the network owner has reserved (VNET-REQ-004). Compare
  it with every network this one connects to or is planned to connect to
  (VNET-STD-001). Expected: no overlap. If it overlaps, get another range before
  you continue. Keep real addresses out of this repository.
- Approved tag values and a flow matrix.
- A protected remote state backend; the
  [example root](../../infra/terraform/examples/virtual-network/README.md)
  defaults to local state and must not be deployed that way.
- A least-privilege deployment identity.

## Routine operations

### Change the VNet

This covers the VNet and its subnets only. See [Operating the connected network](#operating-the-connected-network) for dependencies.

1. Run the local commands in the
   [example root guide](../../infra/terraform/examples/virtual-network/README.md)
   and [VNet control notes](../../infra/policy-as-code/VNet.md).
2. For an address change, list connected networks and dependants first and get
   the network owner's agreement.
3. Create a plan, run the OPA and Checkov plan checks from the control notes,
   and confirm the expected VNet count yourself.
   - The module rejects an `address_space` prefix that is not canonical IPv4
     (VNET-REQ-003). It also rejects `address_space` prefixes that overlap or
     repeat (VNET-REQ-012).
   - The module checks that subnet prefixes are canonical IPv4, but not that
     they are distinct. Compare them yourself and confirm none overlaps or
     repeats (VNET-REQ-012).
4. Review the plan, including any replacement or deletion and any subnet
   impact. Obtain approval, then apply that plan only.

### Add or change a subnet or connection

Subnets are inputs to the component; other connections are outside it.

**Warning: the module turns default outbound access off unless you set it
otherwise. Applying it to an existing subnet can break connectivity.** According
to [default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access):

- Existing virtual machines must be stopped and deallocated before a change to a
  subnet's private setting, in either direction, takes effect on their network
  interfaces. Plan the outage.
- Configured routes with next hop type `Internet` break in a private subnet.

Before changing an existing subnet, list its virtual machines and routes, and
have the replacement outbound method working. Before a change:

1. Record the ingress, egress and inter-segment flows in the flow matrix, with
   both directions of routing (VNET-REQ-002). Get it approved. Check that every
   flow the change adds or removes is in the approved matrix.
2. Have the network owner compare each peering and route the change adds or
   alters with the approved boundaries (VNET-REQ-001). These separate hub and
   workload networks by workload, environment and trust. Expected: none connects
   across a boundary unless the approved design allows it. If one does, stop.
3. Choose an explicit, approved outbound method for each subnet that needs one
   (VNET-REQ-009). Check that the change record names the method and its
   approver. For API versions released after 31 March 2026, new virtual
   networks default to private subnets
   ([default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)).
4. For spoke traffic that leaves Azure, route it through your approved firewall
   or appliance with user-defined routes (VNET-STD-006). Skip this only if the
   design records another approved egress path. The network owner manages the
   route table and passes its ID to the module as `route_table_id`. The example
   root cannot attach one.
5. Confirm only one configuration manages each subnet.
6. Review [NSG](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
   and [routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview)
   behaviour. An absent rule or route does not mean deny.
7. Apply the change as in [Change the VNet](#change-the-vnet).
8. Where you did step 4, check the effective routes of a workload in the subnet.
   Expected: traffic leaving Azure has your firewall or appliance as its next
   hop (VNET-STD-006).
9. Have the workload owner test each flow in the approved matrix (VNET-REQ-011).
   Expected: each is permitted or denied as recorded. If not, stop and go to
   [Failure and recovery](#failure-and-recovery).

### Turn on flow logs

The network owner turns on virtual network flow logs (VNET-STD-004). Storage and
any traffic analytics have charges. The module does not create the flow log.

1. Choose an existing Standard general-purpose v2 storage account in the same region as the VNet
   (VNET-STD-007). Microsoft Learn says the Retention (days) option is only available on
   Standard general-purpose v2 accounts. Nothing checks the account type or the region, so confirm
   both yourself. After any change or rotation of a customer-managed key on the
   account, turn the flow log off and on again and confirm new records appear.
2. Supply the `flow_log` input described in the
   [example root guide](../../infra/terraform/examples/virtual-network/README.md),
   with the retention your organisation sets (VNET-STD-008). If you call the module directly,
   create the flow log in your own configuration.
3. Create a plan. Expected with the example root: it contains
   `azurerm_network_watcher_flow_log.this[0]`.
4. Apply the approved plan. Expected: the flow log is enabled and records arrive
   in the storage account.
5. Read the retention rule on the storage account.

   ```sh
   az storage account management-policy show --account-name <storage-account-name> --resource-group <resource-group>
   ```

   Also open the flow log in Network Watcher and read its Retention (days) value. Expected: it covers the flow
   log blobs and matches the period your organisation set (VNET-STD-008). A rule
   that does not cover those blobs does not count. The module and the example
   root do not read it back.

### Check services reached from this network

This runbook does not create or operate private endpoints, DNS or service access
settings. Before a workload uses a supported Azure service from this network:

1. Have the service owner and network owner connect it through a private
   endpoint (VNET-REQ-008). Expected: the endpoint connection is approved. A
   different route needs an approved exception.
2. Resolve the service name from each intended client (VNET-REQ-015). Expected:
   a private address.
3. Have the service owner disable public network access (VNET-REQ-016).
   Expected: the service shows it as disabled, or an approved exception is
   recorded.

### Periodic review

Your organisation sets how often.

1. As network owner, create a plan from the current configuration. Expected: no
   changes. If there are changes, see "VNet changed outside Terraform" under
   [Failure and recovery](#failure-and-recovery). The plan does not cover
   separately managed dependencies.
2. Inspect effective routes and security rules where workloads exist. Compare
   them with the approved flow matrix and record differences.
3. Review address use, flow approvals and exceptions.
4. Have each workload and service owner test transport on its own paths, and the
   security owner review the results (VNET-REQ-007). Expected: each path uses TLS
   or another approved encrypted transport.
5. Have the governance owner compare effective VNet tags with the approved
   catalogue (VNET-REQ-006). Expected: every value is in the catalogue.
6. Have the governance owner reconcile the tag values with cost reporting
   (VNET-REQ-014). Expected: the reports use the same values, or each difference
   has a recorded reason.

## Monitoring signals to define

No diagnostics or alerts are configured. Owners must define:

- changes to the VNet, subnets, rules, routes and peering;
- peering or gateway connection state;
- address capacity;
- outbound connectivity failures;
- unexpected allowed or denied flows;
- policy compliance and cost.

## Failure and recovery

| Symptom | Steps |
| --- | --- |
| Workload cannot reach a destination | Check name resolution, effective routes, security rules, peering and the return path. Do not open broad rules as a workaround. |
| Subnet has no outbound access | Check whether it is private and which explicit outbound method is configured. |
| Unexpected access path | Escalate to the security owner, contain with an approved rule change and preserve evidence. |
| Overlapping address space | Stop connection work and return it to the network owner. |
| VNet changed outside Terraform | Review a plan before applying; confirm the change is not an authorised emergency fix. |
| VNet or state lost | Recover state from the protected backend and inventory dependants before recreating anything. Follow the recovery exercise below with each dependency owner. |

## Rollback

- Revert the source change, then create and approve a new plan. Do not apply a
  stale plan.
- Treat address, subnet and connectivity changes as potentially disruptive;
  agree rollback or forward-fix steps before applying them.
- A rollback must not weaken a guardrail. Use the exception process instead.

## Operating the connected network

Agree the monitoring interval, recovery objective, contact list and test window
with each dependency owner. Keep raw network details in a restricted evidence store.

### Monitor a client path, VNET-REQ-010

1. The network operator selects a representative approved path and a prohibited case from the approved flow matrix. Record which DNS, endpoint, route, gateway and inspection services each needs.
2. At the agreed interval compare fresh probes, next hops, peering state and log arrival with the baseline. Identify the failing layer before escalating. Missing telemetry is an unknown result.
3. Test the alert path to the named responder. Escalate a prohibited success immediately to the security owner. Record detection and acknowledgement times. Restore monitoring before closing the incident.

### Change a dependency, VNET-REQ-017

1. Map upstream and downstream consumers, Terraform state owners and affected return routes. Obtain the approved change window, previous configuration and rollback criteria.
2. Compare the plan against the flow matrix. Review replacements, rule priorities, route changes, peerings, gateway dependencies and private DNS links. Stop on unknown ownership or broader access.
3. Have the authorised operator change one dependency boundary at a time. Repeat fresh allowed and denied checks after each stage. On failure, stop, preserve the evidence and obtain approval for a new plan against the last working configuration.

### Review drift, VNET-REQ-018

1. Compare the approved configuration with each owner's current resource readback and reviewed plan. Check effective routes, security rules, gateway state, peerings and DNS from the intended clients. Include services managed outside this Terraform state.
2. Link each difference to an approved change or an incident. Ask the incident owner before reversing an emergency control.
3. For unresolved drift, record impact and owner. Recheck the approved fix and the complete path, then keep the clean comparison or the remaining exception reference.

### Recover connectivity, VNET-REQ-019

1. Confirm the incident boundary, recovery target, latest known-good state and last approved configuration. Preserve current evidence and stop conflicting changes. Do not create a second state owner.
2. In a recovery exercise, reconcile actual resources with the protected state. Validate reserved ranges and dependent network IDs before proposing a restoration sequence. Have the service owners restore prerequisites, routes and return path, DNS and endpoint bindings under an approved plan.
3. Confirm telemetry, test each permitted and prohibited path from fresh clients and verify workload health. Measure elapsed time from the start of disruption. Stop handback if isolation or the recovery objective fails.

## Evidence to keep

Keep outside source control, with restricted access: approval, plan and check
results, tested revision, flow matrix, permitted and denied path tests, drift
reviews, exceptions and incident notes. Protect state, plans and outputs.

## Untested items

Rehearse the full change, detection, rollback and recovery sequence. The kit
detected and corrected drift in the default outbound setting on its test subnet.
It did not verify a production backend, assigned policies, workload traffic or recovery.
