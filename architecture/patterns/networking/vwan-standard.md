---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Start a managed routing hub without branch transit

Guidance version 0.1, 13 December 2026. Proposed owner is the networking service owner. Azure tests have not run for this profile.

**Publishing a broad route can divert other tenants. Retain the previous connection and both route tables.**

## Use this pattern?

Start with one Standard WAN and one regional hub using a reserved /23. Leave branch transit off. Connect sites only after route review.
[Standard cannot be downgraded to Basic](https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-about).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-networking.md) and the [reference architecture](../../reference-architectures/networking/virtual-wan-platform.md) to check fit.
You need multi-region global connectivity, SD-WAN, more than 30 branch sites, or transit between VPN and ExpressRoute.

| Outside this profile | Decision |
| --- | --- |
| You need IPv6, NAT Gateway or DDoS Protection in the hub, or full routing control. A self-managed hub-spoke also suits fewer than 30 site-to-site tunnels per region without full mesh. | Revisit the service choice with the workload owner before committing capacity. |

Estimate hub hours, connections, routing capacity and processed traffic against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/networking/virtual-wan/README.md) through its [example](../../../infra/terraform/examples/virtual-wan/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/virtual-wan/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags`, `hub_name`, `hub_prefix` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Compare the proposed hub range with spoke and branch allocations. Name the owners of inspection, gateways and each propagated prefix. | Networking service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Publishing a broad route can divert other tenants. Retain the previous connection and both route tables.
[Basic Virtual WAN supports only site-to-site VPN](https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-about).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Start a managed routing hub without branch transit. The service owner checks the scope and operations checks the outcome.](../../diagrams/networking-vwan-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/networking-vwan-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Compare the proposed hub range with spoke and branch allocations. Name the owners of inspection, gateways and each propagated prefix.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/virtual-wan` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/networking/virtual-wan` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check the hub prefix against every proposed route and estimate the cost of an idle hub. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. An empty hub proves no connectivity. Keep routes and connections separate.
6. After separate connection approval, test a permitted prefix and a prohibited spoke pair in both directions. Compare effective routes at both ends.

## Requirement inheritance

Apply the [resource standard](../../standards/virtual-wan.md) at the stated level. The [operating procedure](../../runbooks/virtual-wan-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| VWAN-STD-001 | Inherited | [`VWAN_STD_001_standard_tier`](../../../infra/terraform/modules/networking/virtual-wan/tests/baseline.tftest.hcl). Confirm the live result in check 001. |
| VWAN-STD-002 | Inherited | [Operator check 002](../../runbooks/virtual-wan-operations.md) applies. Review hub, spoke and branch address plans against limits. |
| VWAN-STD-003 | Inherited | [Operator check 003](../../runbooks/virtual-wan-operations.md) applies. Test permitted, denied and bypass paths between relevant connection types. |
| VWAN-STD-004 | Inherited | [Operator check 004](../../runbooks/virtual-wan-operations.md) applies. Record tables, static routes, propagations and next hops against current prerequisites. |
| VWAN-STD-005 | Inherited | [Operator check 005](../../runbooks/virtual-wan-operations.md) applies under the condition in the standard. Correlate effective routes and security logs in both directions, including bypass tests. |
| VWAN-STD-006 | Inherited | [Operator check 006](../../runbooks/virtual-wan-operations.md) applies. Review direct and inherited assignments against approved roles. |
| VWAN-STD-007 | Inherited | [Operator check 007](../../runbooks/virtual-wan-operations.md) applies. Record encryption coverage and test protocols for applicable connections. |
| VWAN-STD-008 | Inherited | [Operator check 008](../../runbooks/virtual-wan-operations.md) applies. Record failure domains, independent paths, regional support and measured demand. |
| VWAN-STD-009 | Inherited | [Operator check 009](../../runbooks/virtual-wan-operations.md) applies. Test agreed failures, route convergence, security and return paths. |
| VWAN-STD-010 | Inherited | [Operator check 010](../../runbooks/virtual-wan-operations.md) applies. Verify applicable metrics, logs and alert delivery. |
| VWAN-STD-011 | Inherited | [Operator check 011](../../runbooks/virtual-wan-operations.md) applies. Record current DDoS eligibility, approved controls and residual risk. |
| VWAN-STD-012 | Inherited | [Operator check 012](../../runbooks/virtual-wan-operations.md) applies. Document the transition, current restrictions and impact on dependent connections. |
| VWAN-STD-013 | Inherited | [Operator check 013](../../runbooks/virtual-wan-operations.md) applies under the condition in the standard. Inspect versioned gateways, connections and route tables and rehearse restoration. |
| VWAN-STD-014 | Inherited | [Operator check 014](../../runbooks/virtual-wan-operations.md) applies. Record routes, fresh allowed and denied paths and the rollback decision. |
| VWAN-STD-015 | Inherited | [Operator check 015](../../runbooks/virtual-wan-operations.md) applies. Compare capacity, processing, inspection and shared allocation with approved estimates. |

## Run it

On one-way loss, capture learned and advertised prefixes. Check return routing, table associations and the inspection path.
Use the [recovery procedure](../../runbooks/virtual-wan-operations.md). Withdraw only the changed advertisement under network change control. Restore the previous associations and verify paths before resuming propagation.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/vwan-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
