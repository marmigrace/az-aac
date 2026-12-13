---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Separate Fabric workspace publishing from consumption

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Removing a workspace can break reports and dependent shortcuts. Preserve definitions and reconcile recoverability for every critical item first.**

## Use this pattern?

Use one governed workspace per release stage and a separate reader audience. Keep source definitions and original inputs outside the capacity lifecycle.
[Fabric interactions are encrypted and use Entra ID](https://learn.microsoft.com/en-us/fabric/security/security-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-analytics.md) and the [reference architecture](../../reference-architectures/data/microsoft-fabric-platform.md) to check fit.
You want consolidated SaaS analytics.

| Outside this profile | Decision |
| --- | --- |
| The organisation will not accept tenant-level controls in place of some Azure resource controls. | Revisit the service choice with the workload owner before committing capacity. |

Estimate capacity utilisation, concurrency and retained data against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm tenant settings, storage location, capacity assignment and item-specific rollback support. Inventory shortcuts to externally owned data. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Removing a workspace can break reports and dependent shortcuts. Preserve definitions and reconcile recoverability for every critical item first.
[The disaster recovery capacity setting covers OneLake data and not data stored elsewhere](https://learn.microsoft.com/fabric/security/reliability-fabric).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Separate Fabric workspace publishing from consumption. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-fabric-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-fabric-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm tenant settings, storage location, capacity assignment and item-specific rollback support. Inventory shortcuts to externally owned data.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Confirm tenant settings, storage location, capacity assignment and item-specific rollback support. Inventory shortcuts to externally owned data.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use one governed workspace per release stage and a separate reader audience. Keep source definitions and original inputs outside the capacity lifecycle.
4. Publish a sample report, verify refresh time and row totals, then confirm a restricted reader cannot see another audience's data.

## Requirement inheritance

Apply the [resource standard](../../standards/fabric.md) at the stated level. The [operating procedure](../../runbooks/fabric-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| FAB-STD-001 | Inherited | [Operator check 001](../../runbooks/fabric-operations.md) applies. Inspect tenant and workspace settings, supported item types and client tests. |
| FAB-STD-002 | Inherited | [Operator check 002](../../runbooks/fabric-operations.md) applies. Review supported outbound controls and attempt denied transfers. |
| FAB-STD-003 | Inherited | [Operator check 003](../../runbooks/fabric-operations.md) applies. Inspect workspace ownership, role assignments and cross-environment access tests. |
| FAB-STD-004 | Inherited | [Operator check 004](../../runbooks/fabric-operations.md) applies. Inspect tenant settings and denied sharing tests. |
| FAB-STD-005 | Inherited | [Operator check 005](../../runbooks/fabric-operations.md) applies. Inspect service assurance, source connection configuration and key requirements. |
| FAB-STD-006 | Inherited | [Operator check 006](../../runbooks/fabric-operations.md) applies. Inspect capacity allocation, load tests and agreed continuity targets. |
| FAB-STD-007 | Inherited | [Operator check 007](../../runbooks/fabric-operations.md) applies. Inspect item inventory, recovery methods and representative restore tests. |
| FAB-STD-008 | Inherited | [Operator check 008](../../runbooks/fabric-operations.md) applies. Verify protected data copies, access and restoration evidence. |
| FAB-STD-009 | Inherited | [Operator check 009](../../runbooks/fabric-operations.md) applies. Inspect audit access, capacity metrics and tested alerts. |
| FAB-STD-010 | Inherited | [Operator check 010](../../runbooks/fabric-operations.md) applies. Inspect detection rules and response ownership. |
| FAB-STD-011 | Inherited | [Operator check 011](../../runbooks/fabric-operations.md) applies. Inspect capability support record and owner-approved adoption decisions. |
| FAB-STD-012 | Inherited | [Operator check 012](../../runbooks/fabric-operations.md) applies. Inspect representative test results and approved rollback or recovery plan. |
| FAB-STD-013 | Inherited | [Operator check 013](../../runbooks/fabric-operations.md) applies. Inspect consumption reports, allocation rules and capacity reviews. |

## Run it

For stale reports trace the source refresh, pipeline status, semantic model refresh and capacity pressure before changing permissions.
Use the [recovery procedure](../../runbooks/fabric-operations.md). Restore the previous item definitions into a test workspace. Refresh from trusted inputs and reconcile report totals before promoting the repaired version.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/fabric-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
