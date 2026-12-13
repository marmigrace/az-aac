---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Place a subscription under one reviewed parent

Guidance version 0.1, 13 December 2026. Proposed owner is the governance service owner. Azure tests have not run for this profile.

**Moving a subscription changes inherited controls. Returning it may require permissions the operator no longer has.**

## Use this pattern?

Use a dedicated pilot subscription under a workload management group. Keep the current parent and a tested control-plane recovery path on record.
[Management group governance cascades to associated subscriptions](https://learn.microsoft.com/en-us/azure/governance/management-groups/overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/governance/management-groups-subscriptions-platform.md) to check fit.
You run a shared Azure platform and can name owners for the hierarchy, billing and privileged access.

| Outside this profile | Decision |
| --- | --- |
| You need policy definitions, network topology or spend management, which have their own designs. Manual subscription issue may suit a very small estate. | Revisit the service choice with the workload owner before committing capacity. |

Estimate subscription services, shared allocations and governance operations against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Compare inherited assignments, restrictions and effective administrator access at source and destination before any move. | Governance service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Moving a subscription changes inherited controls. Returning it may require permissions the operator no longer has.
[All subscriptions in one management group must trust the same Entra tenant](https://learn.microsoft.com/azure/governance/management-groups/overview).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Place a subscription under one reviewed parent. The service owner checks the scope and operations checks the outcome.](../../diagrams/governance-managementgroups-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/governance-managementgroups-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Compare inherited assignments, restrictions and effective administrator access at source and destination before any move.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Compare inherited assignments, restrictions and effective administrator access at source and destination before any move.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use a dedicated pilot subscription under a workload management group. Keep the current parent and a tested control-plane recovery path on record.
4. Compare the pilot subscription with the expected assignment inventory. Confirm the support team retains access and an unrelated operator is refused.

## Requirement inheritance

Apply the [resource standard](../../standards/management-groups-subscriptions.md) at the stated level. The [operating procedure](../../runbooks/management-groups-subscriptions-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| MGS-STD-001 | Inherited | [Operator check 001](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect tenant hierarchy settings, roles and denied unauthorised changes. |
| MGS-STD-002 | Inherited | [Operator check 002](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect direct and inherited roles, access reviews and elevation controls. |
| MGS-STD-003 | Inherited | [Operator check 003](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect effective policy and access and representative recovery-path tests. |
| MGS-STD-004 | Inherited | [Operator check 004](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect configuration history and tested reconciliation or restoration plan. |
| MGS-STD-005 | Inherited | [Operator check 005](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect export settings, health alerts and tested notification routing. |
| MGS-STD-006 | Inherited | [Operator check 006](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect change audit records, alert ownership and response procedures. |
| MGS-STD-007 | Inherited | [Operator check 007](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect subscription inventory, default placement, owner and baseline acceptance evidence. |
| MGS-STD-008 | Inherited | [Operator check 008](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect hierarchy design and rationale for each management group. |
| MGS-STD-009 | Inherited | [Operator check 009](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect current and target inheritance, impacted workloads and authorised rollback plan. |
| MGS-STD-010 | Inherited | [Operator check 010](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect impact assessment, exports and tested post-transfer access procedure. |
| MGS-STD-011 | Inherited | [Operator check 011](../../runbooks/management-groups-subscriptions-operations.md) applies. Inspect owner metadata, budget coverage and cost allocation reports. |

## Run it

If access changes unexpectedly, pause further moves. Compare inherited roles and policy scope from the recorded source and destination parents.
Use the [recovery procedure](../../runbooks/management-groups-subscriptions-operations.md). Ask the hierarchy owner to review a return to the previous parent. Validate access, billing allocation and policy results after any correction.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/managementgroups-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
