---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Reconcile a monthly budget to an owned export

Guidance version 0.1, 13 December 2026. Proposed owner is the governance service owner. Azure tests have not run for this profile.

**A budget notification does not cap consumption. Changing an export path can duplicate charges in reports.**

## Use this pattern?

Use one monthly budget and one scheduled export for a named spending scope. Allocate shared charges in a separate reconciliation ledger.
[Budgets do not stop resource consumption](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/governance/azure-cost-management-allocation-platform.md) to check fit.
Billing and resource owners can agree access, scope, allocation rules and operational response.

| Outside this profile | Decision |
| --- | --- |
| You need general ledger integration, taxation, invoicing or workload optimisation design. | Revisit the service choice with the workload owner before committing capacity. |

Estimate unallocated spend, duplicate ingestion and export retention against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Agree currency, billing period, amortisation method, recipient and treatment of unallocated costs. Restrict access to the export destination. | Governance service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

A budget notification does not cap consumption. Changing an export path can duplicate charges in reports.
[Expired budgets are automatically deleted](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Reconcile a monthly budget to an owned export. The service owner checks the scope and operations checks the outcome.](../../diagrams/governance-costmanagement-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/governance-costmanagement-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Agree currency, billing period, amortisation method, recipient and treatment of unallocated costs. Restrict access to the export destination.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Agree currency, billing period, amortisation method, recipient and treatment of unallocated costs. Restrict access to the export destination.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use one monthly budget and one scheduled export for a named spending scope. Allocate shared charges in a separate reconciliation ledger.
4. Reconcile a closed period by scope and currency. Test notification delivery and verify a repeated file does not double the total.

## Requirement inheritance

Apply the [resource standard](../../standards/cost-management.md) at the stated level. The [operating procedure](../../runbooks/cost-management-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| COST-STD-001 | Inherited | [Operator check 001](../../runbooks/cost-management-operations.md) applies. Inspect export storage network configuration and supported service connectivity. |
| COST-STD-002 | Inherited | [Operator check 002](../../runbooks/cost-management-operations.md) applies. Inspect Azure and billing role assignments and denied-access tests. |
| COST-STD-003 | Inherited | [Operator check 003](../../runbooks/cost-management-operations.md) applies. Inspect export destination protection and access controls. |
| COST-STD-004 | Inherited | [Operator check 004](../../runbooks/cost-management-operations.md) applies. Inspect export schedule, data freshness and rerun procedure. |
| COST-STD-005 | Inherited | [Operator check 005](../../runbooks/cost-management-operations.md) applies. Inspect protected exports and successful historical report reconstruction. |
| COST-STD-006 | Inherited | [Operator check 006](../../runbooks/cost-management-operations.md) applies. Inspect actual and forecast alert settings and tested notification delivery. |
| COST-STD-007 | Inherited | [Operator check 007](../../runbooks/cost-management-operations.md) applies. Inspect audit events, recipient changes and response ownership. |
| COST-STD-008 | Inherited | [Operator check 008](../../runbooks/cost-management-operations.md) applies. Inspect active budget inventory and renewal schedule. |
| COST-STD-009 | Inherited | [Operator check 009](../../runbooks/cost-management-operations.md) applies. Inspect approved allocation logic, effective dates and reconciliation results. |
| COST-STD-010 | Inherited | [Operator check 010](../../runbooks/cost-management-operations.md) applies. Inspect scoped budgets, recipient ownership and action procedures. |
| COST-STD-011 | Inherited | [Operator check 011](../../runbooks/cost-management-operations.md) applies. Inspect allocation rules, actual or amortised basis and invoice reconciliation. |

## Run it

For a cost spike compare usage dates, new resources, pricing changes and duplicate imports with the source total.
Use the [recovery procedure](../../runbooks/cost-management-operations.md). Reload the last reconciled export into a separate reporting partition. Compare totals and retain adjustments before publishing the corrected view.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/costmanagement-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
