---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Virtual Network runbook

Maturity: guidance. **No step in this runbook has been tested**, and nothing has been
deployed to Azure. VNet work is partial and not verified end to end.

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
| Governance owner | Tag values, policy scope and cost allocation |
| Approver | Authorises changes; must be agreed before use |

## Prerequisites

- An existing resource group and approved region.
- A reserved address range that does not overlap connected or planned
  networks. Keep real addresses out of this repository.
- Approved tag values and a flow matrix.
- A protected remote state backend; the
  [example root](../../infra/terraform/examples/virtual-network/README.md)
  defaults to local state and must not be deployed that way.
- A least-privilege deployment identity.

## Routine operations

### Change the VNet

1. Run the local commands in the
   [example root guide](../../infra/terraform/examples/virtual-network/README.md)
   and [VNet control notes](../../infra/policy-as-code/VNet.md).
2. For an address change, list connected networks and dependants first and get
   the network owner's agreement.
3. Create a plan, run the OPA and Checkov plan checks from the control notes,
   and confirm the expected VNet count yourself.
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

1. Record the approved flows and both directions of routing.
2. Choose an explicit outbound method for any subnet that needs one. For API
   versions released after 31 March 2026, new virtual networks default to
   private subnets
   ([default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)).
3. Confirm only one configuration manages each subnet.
4. Review [NSG](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
   and [routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview)
   behaviour; an absent rule or route does not mean deny.

### Periodic review

- Review drift, address use, flow approvals and exceptions.
- Inspect effective routes and security rules where workloads exist.
- Verify transport protection on workload paths with the security owner.
- Compare effective tags with the approved catalogue and cost reports.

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
| VNet or state lost | Recover state from the protected backend and inventory dependants before recreating anything. No recovery procedure is agreed. |

## Rollback

- Revert the source change, then create and approve a new plan. Do not apply a
  stale plan.
- Treat address, subnet and connectivity changes as potentially disruptive;
  agree rollback or forward-fix steps before applying them.
- A rollback must not weaken a guardrail. Use the exception process instead.

## Evidence to keep

Keep outside source control, with restricted access: approval, plan and check
results, tested revision, flow matrix, permitted and denied path tests, drift
reviews, exceptions and incident notes. Protect state, plans and outputs.

## Untested items

All of this runbook, including deployment, address changes, outbound design,
flow testing, monitoring, recovery and rollback. No Azure Policy assignment or
backend initialisation has occurred. How Azure applies the module's
`default_outbound_access_enabled` setting is unverified.
